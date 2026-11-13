from django.db import transaction
from django.db.models import F
from rest_framework import generics, permissions, status, views
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.catalog.serializers import (
    CapacitySerializer,
    StoreSerializer,
    SyncMetaSerializer,
)
from apps.marketplace.models import Capacity, Store, StoreLike, SyncMeta


def _store_liked_context(request):
    visitor = (
        request.query_params.get('visitor_key')
        or request.query_params.get('visitorKey')
        or ''
    ).strip()[:64]
    liked = set()
    if visitor:
        liked = set(
            StoreLike.objects.filter(visitor_key=visitor).values_list(
                'store_id', flat=True
            )
        )
    return {'liked_store_ids': liked}


class StoreListView(generics.ListAPIView):
    serializer_class = StoreSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        qs = Store.objects.filter(is_active=True)
        kind = (
            self.request.query_params.get('kind')
            or self.request.query_params.get('store_kind')
            or ''
        ).strip().lower()
        if kind in (Store.KIND_ONLINE, Store.KIND_PHYSICAL):
            qs = qs.filter(store_kind=kind)
        return qs

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx.update(_store_liked_context(self.request))
        return ctx


class StoreDetailView(generics.RetrieveAPIView):
    """GET /stores/<id>/ — public hub for one active store."""

    serializer_class = StoreSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = 'pk'
    lookup_url_kwarg = 'id'

    def get_queryset(self):
        return Store.objects.filter(is_active=True)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx.update(_store_liked_context(self.request))
        return ctx


class StoreDiscountCodeView(views.APIView):
    """GET /stores/<id>/discount-code/ — real code for a logged-in user."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, id=None):
        store = Store.objects.filter(pk=id, is_active=True).first()
        if store is None or not store.affiliate_is_live() or not store.show_code_on_site:
            return Response(
                {'detail': 'کد تخفیفی برای این فروشگاه نیست.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        code = (store.referral_code or '').strip()
        if not code:
            return Response(
                {'detail': 'کد تخفیفی برای این فروشگاه نیست.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response({'referral_code': code})


class StoreLikeToggleView(views.APIView):
    """POST /stores/<id>/like/ — toggle like for visitor_key."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'like'

    def post(self, request, id=None):
        store = Store.objects.filter(pk=id, is_active=True).first()
        if not store:
            return Response({'detail': 'فروشگاه یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)

        visitor = (
            request.data.get('visitor_key')
            or request.data.get('visitorKey')
            or ''
        ).strip()[:64]
        if len(visitor) < 8:
            return Response(
                {'detail': 'visitorKey نامعتبر است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = request.user if getattr(request.user, 'is_authenticated', False) else None

        with transaction.atomic():
            existing = (
                StoreLike.objects.select_for_update()
                .filter(store=store, visitor_key=visitor)
                .first()
            )
            if existing:
                existing.delete()
                Store.objects.filter(pk=store.pk, likes_count__gt=0).update(
                    likes_count=F('likes_count') - 1
                )
                liked = False
            else:
                StoreLike.objects.create(
                    store=store,
                    visitor_key=visitor,
                    user=user if user else None,
                )
                Store.objects.filter(pk=store.pk).update(
                    likes_count=F('likes_count') + 1
                )
                liked = True

        store.refresh_from_db(fields=['likes_count'])
        return Response(
            {
                'ok': True,
                'store_id': store.id,
                'liked': liked,
                'likes_count': store.likes_count,
            }
        )


class CapacityListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    queryset = Capacity.objects.all()
    serializer_class = CapacitySerializer


class SyncMetaView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        from apps.common.http_cache import apply_public_cache
        from apps.marketplace.models import Offer

        meta = SyncMeta.objects.filter(key='offers').first()
        # Empty SyncMeta used to leave the homepage timestamp blank forever.
        if not meta or not meta.synced_at:
            offer_count = Offer.objects.count()
            latest = (
                Offer.objects.order_by('-synced_at', '-updated_at')
                .values_list('synced_at', 'updated_at')
                .first()
                if offer_count
                else None
            )
            synced_at = None
            if latest:
                synced_at = latest[0] or latest[1]
            meta, _ = SyncMeta.objects.update_or_create(
                key='offers',
                defaults={
                    'synced_at': synced_at,
                    'offer_count': offer_count,
                    'note': (meta.note if meta else '') or 'derived-from-offers',
                },
            )
        return apply_public_cache(Response(SyncMetaSerializer(meta).data))
