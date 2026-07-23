from rest_framework import generics, views, response
from django.db.models import Prefetch, Q

from apps.catalog.models import Game
from apps.marketplace.models import Offer
from apps.marketplace.services_sync import games_with_stock_offers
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

    def get_queryset(self):
        # Only games with at least one live in-stock capacity/offer
        qs = _prefetch_stock(games_with_stock_offers())
        console = self.request.query_params.get('console', 'all')
        if console and console != 'all':
            qs = qs.filter(console=console)
        return qs


class TrendingGamesView(generics.ListAPIView):
    serializer_class = GameListSerializer

    def get_queryset(self):
        return _prefetch_stock(games_with_stock_offers().filter(trending=True))


class GameSearchView(generics.ListAPIView):
    serializer_class = GameListSerializer

    def get_queryset(self):
        q = (self.request.query_params.get('q') or '').strip()
        qs = _prefetch_stock(games_with_stock_offers())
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
        # Featured banners only for games that currently have stock
        stock_ids = set(games_with_stock_offers().values_list('id', flat=True))
        games = (
            Game.objects.filter(featured=True, id__in=stock_ids)
            .exclude(banner='')
            .order_by('id')
        )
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
