from rest_framework import generics, views, response, status
from django.db.models import Prefetch, Q

from apps.catalog.models import Game
from apps.marketplace.models import Offer
from apps.catalog.serializers import (
    GameListSerializer,
    GameDetailSerializer,
    BannerSerializer,
)


class GameListView(generics.ListAPIView):
    serializer_class = GameListSerializer

    def get_queryset(self):
        qs = Game.objects.all().prefetch_related(
            Prefetch('offers', queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'))
        )
        console = self.request.query_params.get('console', 'all')
        if console and console != 'all':
            qs = qs.filter(console=console)
        return qs


class TrendingGamesView(generics.ListAPIView):
    serializer_class = GameListSerializer

    def get_queryset(self):
        return Game.objects.filter(trending=True).prefetch_related(
            Prefetch('offers', queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'))
        )


class GameSearchView(generics.ListAPIView):
    serializer_class = GameListSerializer

    def get_queryset(self):
        q = (self.request.query_params.get('q') or '').strip()
        qs = Game.objects.all().prefetch_related(
            Prefetch('offers', queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'))
        )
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
        Prefetch('offers', queryset=Offer.objects.filter(in_stock=True).select_related('store', 'capacity'))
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
        games = Game.objects.filter(featured=True).exclude(banner='').order_by('id')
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
