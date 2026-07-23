from rest_framework import generics, views, response
from django.db.models import Prefetch, Q

from apps.catalog.models import Game
from apps.catalog.ordering import catalog_ordered
from apps.marketplace.models import Offer
from apps.common.pagination import SitePagination
from apps.catalog.serializers import (
    GameListSerializer,
    GameDetailSerializer,
    BannerSerializer,
)


def _prefetch_stock(qs):
    return qs.prefetch_related(
        Prefetch(
            'offers',
            queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'),
        )
    )


class GameListView(generics.ListAPIView):
    serializer_class = GameListSerializer
    pagination_class = SitePagination

    def get_queryset(self):
        qs = _prefetch_stock(catalog_ordered())
        console = self.request.query_params.get('console', 'all')
        if console and console != 'all':
            qs = qs.filter(console=console)
        return qs


class TrendingGamesView(generics.ListAPIView):
    """Home strip — up to 10 trending catalog games (same price/stock order)."""

    serializer_class = GameListSerializer
    pagination_class = None

    def get_queryset(self):
        return _prefetch_stock(catalog_ordered(Game.objects.filter(trending=True)))

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())[:10]
        serializer = self.get_serializer(qs, many=True)
        return response.Response(serializer.data)


class FeaturedGamesView(generics.ListAPIView):
    """Month-1 launch / featured strip — up to 20 games."""

    serializer_class = GameListSerializer
    pagination_class = None

    def get_queryset(self):
        return _prefetch_stock(catalog_ordered(Game.objects.filter(featured=True)))

    def list(self, request, *args, **kwargs):
        qs = self.filter_queryset(self.get_queryset())[:20]
        serializer = self.get_serializer(qs, many=True)
        return response.Response(serializer.data)


class GameSearchView(generics.ListAPIView):
    serializer_class = GameListSerializer
    pagination_class = SitePagination

    def get_queryset(self):
        q = (self.request.query_params.get('q') or '').strip()
        qs = _prefetch_stock(catalog_ordered())
        if not q:
            return qs.none()
        return qs.filter(
            Q(title__icontains=q)
            | Q(title_fa__icontains=q)
            | Q(id__icontains=q)
        )


class GameDetailView(generics.RetrieveAPIView):
    serializer_class = GameDetailSerializer
    lookup_field = 'id'
    queryset = Game.objects.all().prefetch_related(
        Prefetch(
            'offers',
            queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'),
        )
    )

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        capacity = self.request.query_params.get('capacity')
        if capacity:
            try:
                ctx['capacity'] = int(capacity)
            except ValueError:
                ctx['capacity'] = None
        return ctx


class BannerListView(views.APIView):
    def get(self, request):
        games = catalog_ordered(Game.objects.filter(featured=True).exclude(banner=''))
        data = []
        for g in games:
            platforms = g.platforms or []
            data.append(
                {
                    'game_id': g.id,
                    'title': g.title,
                    'title_fa': g.title_fa,
                    'banner': g.banner,
                    'platform': (platforms[0] if platforms else 'ps5').upper(),
                    'score': g.score,
                }
            )
        return response.Response(BannerSerializer(data, many=True).data)
