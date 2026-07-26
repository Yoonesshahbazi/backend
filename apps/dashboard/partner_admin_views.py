"""Staff endpoints for partner panel access + catalog import review."""
from __future__ import annotations

import re
import uuid

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework import status, views, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.common.pagination import AdminPagination
from apps.common.permissions import IsStaffUser
from apps.marketplace.models import (
    PartnerCatalogImport,
    PartnershipRequest,
    Store,
    StorePartnerAccess,
)
from apps.partner.services import (
    apply_catalog_import,
    get_activated_partnership,
    partner_panel_url,
)

User = get_user_model()


def _partnership_meta(store: Store) -> dict:
    activated = get_activated_partnership(store)
    if activated:
        return {
            'partnership_id': activated.id,
            'partnership_status': activated.status,
            'partnership_activated': True,
            'company_name': activated.store_name or store.name_fa or store.name,
            'can_approve': True,
        }
    linked = (
        PartnershipRequest.objects.filter(created_store=store)
        .order_by('-updated_at', '-id')
        .first()
    )
    if linked:
        return {
            'partnership_id': linked.id,
            'partnership_status': linked.status,
            'partnership_activated': False,
            'company_name': linked.store_name or store.name_fa or store.name,
            'can_approve': False,
        }
    return {
        'partnership_id': None,
        'partnership_status': None,
        'partnership_activated': False,
        'company_name': store.name_fa or store.name,
        'can_approve': False,
    }


def _access_payload(access: StorePartnerAccess, *, password: str | None = None) -> dict:
    store = access.store
    data = {
        'store_id': store.id,
        'store_name': store.name_fa or store.name,
        'username': access.user.username,
        'is_active': access.is_active,
        'invite_token': str(access.invite_token),
        'panel_url': partner_panel_url(access.invite_token),
        'logo': store.logo or '',
        'logo_required': not bool((store.logo or '').strip()),
        'created_at': access.created_at.isoformat() if access.created_at else None,
    }
    if password is not None:
        data['password'] = password
        data['detail'] = (
            'دسترسی ساخته شد. لینک و رمز را برای فروشنده ارسال کنید '
            '(رمز فقط همین‌بار نمایش داده می‌شود).'
        )
    return data


class StorePartnerAccessView(views.APIView):
    """GET/POST /manage/stores/<id>/partner-access/"""

    permission_classes = [IsStaffUser]

    def get(self, request, id=None):
        store = Store.objects.filter(pk=id).first()
        if not store:
            return Response({'detail': 'Store not found'}, status=status.HTTP_404_NOT_FOUND)
        access = (
            StorePartnerAccess.objects.select_related('user', 'store')
            .filter(store=store)
            .first()
        )
        if not access:
            return Response(
                {
                    'exists': False,
                    'store_id': store.id,
                    'logo': store.logo or '',
                    'logo_required': not bool((store.logo or '').strip()),
                    'panel_url': None,
                }
            )
        return Response({'exists': True, **_access_payload(access)})

    def post(self, request, id=None):
        store = Store.objects.filter(pk=id).first()
        if not store:
            return Response({'detail': 'Store not found'}, status=status.HTTP_404_NOT_FOUND)

        logo = (request.data.get('logo') or store.logo or '').strip()
        if logo and logo != (store.logo or ''):
            store.logo = logo
            store.save(update_fields=['logo'])
        if not (store.logo or '').strip():
            return Response(
                {
                    'detail': 'قبل از ایجاد دسترسی، لوگوی فروشگاه را تنظیم کنید.',
                    'logo_required': True,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        username = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        if not username or not password:
            return Response(
                {'detail': 'username و password الزامی هستند.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if len(password) < 6:
            return Response(
                {'detail': 'رمز عبور حداقل ۶ کاراکتر باشد.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not re.match(r'^[A-Za-z0-9_.@+-]{3,64}$', username):
            return Response(
                {
                    'detail': 'نام کاربری فقط حروف لاتین/عدد و ._@+- (۳–۶۴ کاراکتر).',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        reset_token = bool(request.data.get('resetInvite') or request.data.get('reset_invite'))

        with transaction.atomic():
            access = (
                StorePartnerAccess.objects.select_related('user')
                .filter(store=store)
                .first()
            )
            if access:
                user = access.user
                # username change if free
                if user.username != username:
                    if User.objects.filter(username__iexact=username).exclude(pk=user.pk).exists():
                        return Response(
                            {'detail': 'این نام کاربری قبلاً استفاده شده است.'},
                            status=status.HTTP_400_BAD_REQUEST,
                        )
                    user.username = username
                user.set_password(password)
                user.is_staff = False
                user.is_active = True
                user.save()
                access.is_active = True
                access.password_rotated_at = timezone.now()
                if reset_token:
                    access.invite_token = uuid.uuid4()
                access.created_by = request.user
                access.save()
            else:
                if User.objects.filter(username__iexact=username).exists():
                    return Response(
                        {'detail': 'این نام کاربری قبلاً استفاده شده است.'},
                        status=status.HTTP_400_BAD_REQUEST,
                    )
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    is_staff=False,
                    is_active=True,
                )
                access = StorePartnerAccess.objects.create(
                    store=store,
                    user=user,
                    is_active=True,
                    password_rotated_at=timezone.now(),
                    created_by=request.user,
                )

        return Response(
            _access_payload(access, password=password),
            status=status.HTTP_201_CREATED,
        )


class StorePartnerAccessDisableView(views.APIView):
    permission_classes = [IsStaffUser]

    def post(self, request, id=None):
        access = StorePartnerAccess.objects.filter(store_id=id).first()
        if not access:
            return Response({'detail': 'دسترسی وجود ندارد'}, status=status.HTTP_404_NOT_FOUND)
        access.is_active = False
        access.save(update_fields=['is_active', 'updated_at'])
        access.user.is_active = False
        access.user.save(update_fields=['is_active'])
        return Response({'ok': True, 'is_active': False})


class PartnerCatalogImportAdminViewSet(viewsets.ViewSet):
    permission_classes = [IsStaffUser]
    pagination_class = AdminPagination

    def list(self, request):
        status_q = (request.query_params.get('status') or 'pending').strip().lower()
        qs = PartnerCatalogImport.objects.select_related(
            'store', 'uploaded_by', 'reviewed_by'
        ).order_by('-created_at')
        if status_q and status_q != 'all':
            qs = qs.filter(status=status_q)
        store_id = (request.query_params.get('store') or '').strip()
        if store_id:
            qs = qs.filter(store_id=store_id)

        paginator = AdminPagination()
        page = paginator.paginate_queryset(qs, request)
        rows = page if page is not None else qs[:100]

        def serialize(i: PartnerCatalogImport):
            meta = _partnership_meta(i.store)
            return {
                'id': i.id,
                'store_id': i.store_id,
                'store_name': i.store.name_fa or i.store.name,
                'file_name': i.file_name,
                'status': i.status,
                'row_count': len(i.rows or []),
                'rows_preview': (i.rows or [])[:5],
                'admin_note': i.admin_note,
                'uploaded_by': getattr(i.uploaded_by, 'username', None),
                'created_at': i.created_at.isoformat(),
                'reviewed_at': i.reviewed_at.isoformat() if i.reviewed_at else None,
                **meta,
            }

        data = [serialize(i) for i in rows]
        if page is not None:
            return paginator.get_paginated_response(data)
        return Response({'results': data, 'count': len(data)})

    def retrieve(self, request, pk=None):
        i = (
            PartnerCatalogImport.objects.select_related('store', 'uploaded_by')
            .filter(pk=pk)
            .first()
        )
        if not i:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        meta = _partnership_meta(i.store)
        return Response(
            {
                'id': i.id,
                'store_id': i.store_id,
                'store_name': i.store.name_fa or i.store.name,
                'file_name': i.file_name,
                'status': i.status,
                'rows': i.rows,
                'admin_note': i.admin_note,
                'created_at': i.created_at.isoformat(),
                **meta,
            }
        )

    @action(detail=True, methods=['post'], url_path='approve')
    def approve(self, request, pk=None):
        i = PartnerCatalogImport.objects.select_related('store').filter(pk=pk).first()
        if not i:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        if i.status == PartnerCatalogImport.STATUS_APPROVED:
            return Response({'detail': 'قبلاً تایید شده', 'id': i.id})
        meta = _partnership_meta(i.store)
        if not meta['can_approve']:
            return Response(
                {
                    'detail': (
                        'انتشار اکسل وابسته به تایید درخواست همکاری است. '
                        'ابتدا درخواست همکاری این فروشگاه را در تب «درخواست همکاری» فعال کنید؛ '
                        f'سپس اکسل با نام «{meta["company_name"]}» روی سایت منتشر می‌شود.'
                    ),
                    'partnership_activated': False,
                    'partnership_status': meta['partnership_status'],
                    'partnership_id': meta['partnership_id'],
                    'company_name': meta['company_name'],
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            summary = apply_catalog_import(i)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        i.status = PartnerCatalogImport.STATUS_APPROVED
        i.reviewed_by = request.user
        i.reviewed_at = timezone.now()
        i.admin_note = (request.data.get('note') or i.admin_note or '')[:2000]
        i.save(
            update_fields=[
                'status',
                'reviewed_by',
                'reviewed_at',
                'admin_note',
                'updated_at',
            ]
        )
        return Response({'ok': True, 'id': i.id, 'status': i.status, **summary})

    @action(detail=True, methods=['post'], url_path='reject')
    def reject(self, request, pk=None):
        i = PartnerCatalogImport.objects.filter(pk=pk).first()
        if not i:
            return Response({'detail': 'Not found'}, status=status.HTTP_404_NOT_FOUND)
        i.status = PartnerCatalogImport.STATUS_REJECTED
        i.reviewed_by = request.user
        i.reviewed_at = timezone.now()
        i.admin_note = (request.data.get('note') or 'رد شد')[:2000]
        i.save(
            update_fields=[
                'status',
                'reviewed_by',
                'reviewed_at',
                'admin_note',
                'updated_at',
            ]
        )
        return Response({'ok': True, 'id': i.id, 'status': i.status})
