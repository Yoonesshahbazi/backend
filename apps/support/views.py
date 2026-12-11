from django.db.models import OuterRef, Subquery
from django.http import FileResponse
from rest_framework import permissions, status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.pagination import AdminPagination, SitePagination
from apps.common.permissions import IsStaffUser
from apps.support.models import Ticket, TicketAttachment, TicketMessage, TicketNotice
from apps.support.serializers import (
    TicketCategorySerializer,
    TicketDetailSerializer,
    TicketListSerializer,
)
from apps.support.services import (
    close_as_staff,
    ensure_default_categories,
    mark_read_for_staff,
    mark_read_for_user,
    open_ticket_as_staff,
    open_ticket_as_user,
    reply_as_staff,
    reply_as_user,
)


def _uploads(request):
    return request.FILES.getlist('files')


def _ticket_qs():
    preview = (
        TicketMessage.objects.filter(ticket=OuterRef('pk'))
        .order_by('-id')
        .values('body')[:1]
    )
    return (
        Ticket.objects.select_related('category', 'user', 'user__profile')
        .annotate(preview_body=Subquery(preview))
    )


def _detail_qs():
    return _ticket_qs().prefetch_related('messages__attachments', 'messages__author')


def _attachment_response(attachment):
    from urllib.parse import quote

    try:
        handle = attachment.file.open('rb')
    except OSError:
        return Response({'detail': 'فایل پیدا نشد.'}, status=status.HTTP_404_NOT_FOUND)
    content_type = attachment.content_type or 'application/octet-stream'
    response = FileResponse(handle, content_type=content_type)
    name = (attachment.original_name or 'file').replace('"', '').replace('\n', '')[:160]
    ascii_name = ''.join(ch if 32 <= ord(ch) < 127 else '_' for ch in name) or 'file'
    response['Content-Disposition'] = (
        f"inline; filename=\"{ascii_name}\"; filename*=UTF-8''{quote(name)}"
    )
    response['X-Content-Type-Options'] = 'nosniff'
    response['Cache-Control'] = 'private, no-store'
    return response


class CategoryListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        categories = ensure_default_categories()
        return Response(TicketCategorySerializer(categories, many=True).data)


class TicketListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    pagination_class = SitePagination

    def get(self, request):
        qs = _ticket_qs().filter(user=request.user)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs, request, view=self)
        data = TicketListSerializer(page, many=True, context={'request': request}).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        ticket = open_ticket_as_user(
            user=request.user,
            category_slug=request.data.get('category'),
            subject=request.data.get('subject'),
            body=request.data.get('body'),
            files=_uploads(request),
        )
        ticket = _detail_qs().get(pk=ticket.pk)
        return Response(
            TicketDetailSerializer(ticket, context={'request': request}).data,
            status=status.HTTP_201_CREATED,
        )


class TicketDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, ticket_id):
        ticket = _detail_qs().filter(pk=ticket_id, user=request.user).first()
        if not ticket:
            return Response({'detail': 'تیکت پیدا نشد.'}, status=status.HTTP_404_NOT_FOUND)
        mark_read_for_user(ticket, request.user)
        return Response(TicketDetailSerializer(ticket, context={'request': request}).data)


class TicketReplyView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, ticket_id):
        reply_as_user(
            user=request.user,
            ticket_id=ticket_id,
            body=request.data.get('body'),
            files=_uploads(request),
        )
        ticket = _detail_qs().get(pk=ticket_id, user=request.user)
        return Response(TicketDetailSerializer(ticket, context={'request': request}).data)


class UnreadCountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        count = TicketNotice.objects.filter(user=request.user, read_at__isnull=True).count()
        return Response({'count': count})


class NoticeListView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        notices = (
            TicketNotice.objects.filter(user=request.user, read_at__isnull=True)
            .select_related('ticket')
            .order_by('-id')[:8]
        )
        return Response(
            {
                'count': TicketNotice.objects.filter(
                    user=request.user, read_at__isnull=True
                ).count(),
                'results': [
                    {
                        'id': notice.id,
                        'kind': notice.kind,
                        'summary': notice.summary,
                        'ticket_id': notice.ticket_id,
                        'subject': notice.ticket.subject,
                        'number_label': f'CM-{notice.ticket.number}',
                        'created_at': notice.created_at,
                    }
                    for notice in notices
                ],
            }
        )


class AttachmentDownloadView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, attachment_id):
        attachment = (
            TicketAttachment.objects.select_related('message__ticket')
            .filter(pk=attachment_id, message__ticket__user=request.user)
            .first()
        )
        if not attachment or not attachment.file:
            return Response({'detail': 'فایل پیدا نشد.'}, status=status.HTTP_404_NOT_FOUND)
        return _attachment_response(attachment)


class StaffTicketListCreateView(APIView):
    permission_classes = [IsStaffUser]
    parser_classes = [MultiPartParser, FormParser]
    pagination_class = AdminPagination

    def get(self, request):
        from django.db.models import Q

        qs = _ticket_qs()
        category = (request.query_params.get('category') or '').strip()
        if category and category != 'all':
            qs = qs.filter(category__slug=category)
        ticket_status = (request.query_params.get('status') or '').strip()
        if ticket_status and ticket_status != 'all':
            qs = qs.filter(status=ticket_status)
        q = (request.query_params.get('q') or '').strip()
        if q:
            query = (
                Q(subject__icontains=q)
                | Q(user__username__icontains=q)
                | Q(user__profile__phone__icontains=q)
            )
            if q.isdigit():
                query |= Q(number=int(q))
            qs = qs.filter(query)
        paginator = self.pagination_class()
        page = paginator.paginate_queryset(qs.distinct(), request, view=self)
        data = TicketListSerializer(
            page,
            many=True,
            context={'request': request, 'include_user': True, 'attachment_scope': 'staff'},
        ).data
        return paginator.get_paginated_response(data)

    def post(self, request):
        ticket = open_ticket_as_staff(
            staff=request.user,
            user_id=request.data.get('userId') or request.data.get('user_id'),
            category_slug=request.data.get('category'),
            subject=request.data.get('subject'),
            body=request.data.get('body'),
            files=_uploads(request),
        )
        ticket = _detail_qs().get(pk=ticket.pk)
        return Response(
            TicketDetailSerializer(
                ticket,
                context={'request': request, 'include_user': True, 'attachment_scope': 'staff'},
            ).data,
            status=status.HTTP_201_CREATED,
        )


class StaffTicketDetailView(APIView):
    permission_classes = [IsStaffUser]

    def get(self, request, ticket_id):
        ticket = _detail_qs().filter(pk=ticket_id).first()
        if not ticket:
            return Response({'detail': 'تیکت پیدا نشد.'}, status=status.HTTP_404_NOT_FOUND)
        mark_read_for_staff(ticket)
        return Response(
            TicketDetailSerializer(
                ticket,
                context={'request': request, 'include_user': True, 'attachment_scope': 'staff'},
            ).data
        )


class StaffTicketReplyView(APIView):
    permission_classes = [IsStaffUser]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request, ticket_id):
        reply_as_staff(
            staff=request.user,
            ticket_id=ticket_id,
            body=request.data.get('body'),
            files=_uploads(request),
        )
        ticket = _detail_qs().get(pk=ticket_id)
        return Response(
            TicketDetailSerializer(
                ticket,
                context={'request': request, 'include_user': True, 'attachment_scope': 'staff'},
            ).data
        )


class StaffTicketCloseView(APIView):
    permission_classes = [IsStaffUser]

    def post(self, request, ticket_id):
        close_as_staff(staff=request.user, ticket_id=ticket_id)
        ticket = _detail_qs().get(pk=ticket_id)
        return Response(
            TicketDetailSerializer(
                ticket,
                context={'request': request, 'include_user': True, 'attachment_scope': 'staff'},
            ).data
        )


class StaffAttachmentDownloadView(APIView):
    permission_classes = [IsStaffUser]

    def get(self, request, attachment_id):
        attachment = TicketAttachment.objects.filter(pk=attachment_id).first()
        if not attachment or not attachment.file:
            return Response({'detail': 'فایل پیدا نشد.'}, status=status.HTTP_404_NOT_FOUND)
        return _attachment_response(attachment)


class StaffCategoryListView(APIView):
    permission_classes = [IsStaffUser]

    def get(self, request):
        categories = ensure_default_categories()
        return Response(TicketCategorySerializer(categories, many=True).data)
