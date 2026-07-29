from rest_framework import generics, permissions, views, response
from django.db.models import Prefetch, Q

from apps.catalog.models import Game
from apps.catalog.ordering import catalog_ordered, popular_hourly_shuffled
from apps.marketplace.models import Offer, SponsorAd, Store
from apps.common.pagination import SitePagination
from apps.catalog.serializers import (
    GameListSerializer,
    GameDetailSerializer,
    BannerSerializer,
    SponsorAdPublicSerializer,
)


def _parse_store_kind(request):
    raw = (
        request.query_params.get('store_kind')
        or request.query_params.get('kind')
        or ''
    ).strip().lower()
    if raw in (Store.KIND_ONLINE, Store.KIND_PHYSICAL):
        return raw
    return None


def _prefetch_stock(qs, store_kind=None):
    offer_qs = Offer.objects.filter(in_stock=True).select_related('store', 'capacity')
    if store_kind:
        offer_qs = offer_qs.filter(store__store_kind=store_kind)
    return qs.prefetch_related(Prefetch('offers', queryset=offer_qs))


def _games_for_kind(store_kind=None, base_qs=None):
    """
    Kind-scoped catalog: same ordering rules, offer set limited to that store kind.
    When kind is set, only games with at least one offer from that kind are listed
    so online and physical channels stay fully separate.
    """
    qs = base_qs if base_qs is not None else Game.objects.all()
    if store_kind:
        qs = qs.filter(offers__store__store_kind=store_kind).distinct()
    return _prefetch_stock(catalog_ordered(qs, store_kind=store_kind), store_kind)


class GameListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = GameListSerializer
    pagination_class = SitePagination

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['store_kind'] = _parse_store_kind(self.request)
        return ctx

    def get_queryset(self):
        store_kind = _parse_store_kind(self.request)
        console = self.request.query_params.get('console', 'all')
        label = (self.request.query_params.get('label') or 'all').strip().lower()
        store_id = (
            self.request.query_params.get('store')
            or self.request.query_params.get('storeId')
            or ''
        ).strip()

        # Popular: in-stock only + hourly shuffle (not price/catalog order)
        if label == 'popular':
            base = Game.objects.all()
            if console and console != 'all':
                base = base.filter(console=console)
            qs = _prefetch_stock(
                popular_hourly_shuffled(base, store_kind=store_kind),
                store_kind,
            )
            if store_id:
                store_filter = Q(
                    offers__store_id=store_id,
                    offers__in_stock=True,
                )
                if store_kind:
                    store_filter &= Q(offers__store__store_kind=store_kind)
                qs = qs.filter(store_filter).distinct()
            return qs

        qs = _games_for_kind(store_kind)

        if console and console != 'all':
            qs = qs.filter(console=console)

        # Home / list special labels (mutually exclusive with console chips on front)
        if label in ('playstation', 'xbox'):
            qs = qs.filter(console=label)
        elif label in ('good_value', 'good-value', 'value'):
            qs = qs.filter(good_value=True)
        elif label == 'newest':
            qs = qs.filter(newest=True)

        # Games with at least one in-stock offer from this store
        if store_id:
            store_filter = Q(
                offers__store_id=store_id,
                offers__in_stock=True,
            )
            if store_kind:
                store_filter &= Q(offers__store__store_kind=store_kind)
            qs = qs.filter(store_filter).distinct()

        return qs


class TrendingGamesView(generics.ListAPIView):
    """Home strip — up to 10 trending catalog games (same price/stock order)."""

    permission_classes = [permissions.AllowAny]
    serializer_class = GameListSerializer
    pagination_class = None

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['store_kind'] = _parse_store_kind(self.request) or Store.KIND_ONLINE
        return ctx

    def get_queryset(self):
        store_kind = _parse_store_kind(self.request) or Store.KIND_ONLINE
        return _games_for_kind(
            store_kind,
            Game.objects.filter(trending=True),
        )

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())[:10]
        serializer = self.get_serializer(qs, many=True)
        return response.Response(serializer.data)


class FeaturedGamesView(generics.ListAPIView):
    """Month-1 launch / featured strip — up to 20 games."""

    permission_classes = [permissions.AllowAny]
    serializer_class = GameListSerializer
    pagination_class = None

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['store_kind'] = _parse_store_kind(self.request) or Store.KIND_ONLINE
        return ctx

    def get_queryset(self):
        store_kind = _parse_store_kind(self.request) or Store.KIND_ONLINE
        return _games_for_kind(
            store_kind,
            Game.objects.filter(featured=True),
        )

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())[:20]
        serializer = self.get_serializer(qs, many=True)
        return response.Response(serializer.data)


class GameSearchView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = GameListSerializer
    pagination_class = SitePagination

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['store_kind'] = _parse_store_kind(self.request)
        return ctx

    def get_queryset(self):
        from apps.catalog.search import search_games_queryset

        q = (self.request.query_params.get('q') or '').strip()
        store_kind = _parse_store_kind(self.request)
        console = (self.request.query_params.get('console') or 'all').strip()
        base = Game.objects.all()
        if store_kind:
            base = base.filter(offers__store__store_kind=store_kind).distinct()
        if console and console != 'all':
            base = base.filter(console=console)
        if not q:
            return base.none()
        ranked = search_games_queryset(base, q, store_kind=store_kind)
        return _prefetch_stock(ranked, store_kind)


class GameDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = GameDetailSerializer
    lookup_field = 'id'

    def get_queryset(self):
        store_kind = _parse_store_kind(self.request)
        offer_qs = Offer.objects.filter(in_stock=True).select_related('store', 'capacity')
        if store_kind:
            offer_qs = offer_qs.filter(store__store_kind=store_kind)
        return Game.objects.all().prefetch_related(
            Prefetch('offers', queryset=offer_qs)
        )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        capacity = self.request.query_params.get('capacity')
        if capacity:
            try:
                ctx['capacity'] = int(capacity)
            except ValueError:
                ctx['capacity'] = None
        ctx['store_kind'] = _parse_store_kind(self.request)
        return ctx


class BannerListView(views.APIView):
    """Homepage carousel: campaigns first, then sponsors (or featured games)."""

    permission_classes = [permissions.AllowAny]

    def get(self, request):
        from apps.catalog.campaign_banners import HOME_CAMPAIGN_BANNERS
        from apps.marketplace.services_sponsor import live_sponsor_ads_qs

        campaigns = BannerSerializer(HOME_CAMPAIGN_BANNERS, many=True).data
        ads = live_sponsor_ads_qs()
        if ads.exists():
            return response.Response(
                list(campaigns) + list(SponsorAdPublicSerializer(ads, many=True).data)
            )

        # Banners feed the online storefront
        games = catalog_ordered(
            Game.objects.filter(featured=True).exclude(banner=''),
            store_kind=Store.KIND_ONLINE,
        )
        data = []
        for g in games:
            platforms = g.platforms or []
            data.append(
                {
                    'id': g.id,
                    'kind': 'game',
                    'game_id': g.id,
                    'title': g.title,
                    'title_fa': g.title_fa,
                    'banner': g.banner,
                    'label': '',
                    'link_url': '',
                    'store_id': None,
                    'platform': (platforms[0] if platforms else 'ps5').upper(),
                    'score': g.score,
                }
            )
        return response.Response(
            list(campaigns) + list(BannerSerializer(data, many=True).data)
        )
