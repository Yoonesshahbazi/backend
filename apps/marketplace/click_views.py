"""Public outbound click tracking."""
from __future__ import annotations

from rest_framework import permissions, status, views
from rest_framework.response import Response

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, OutboundClick, Store


class OutboundClickCreateView(views.APIView):
    """Record a click from the storefront to an external store URL."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def post(self, request):
        store_id = (
            request.data.get('storeId')
            or request.data.get('store_id')
            or request.data.get('store')
        )
        game_id = (
            request.data.get('gameId')
            or request.data.get('game_id')
            or request.data.get('game')
        )
        capacity_raw = request.data.get('capacity')
        url = (request.data.get('url') or '').strip()

        if not store_id:
            return Response(
                {'detail': 'storeId is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not url or not url.startswith(('http://', 'https://')):
            return Response(
                {'detail': 'valid url is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        store = Store.objects.filter(id=store_id, is_active=True).first()
        if not store:
            return Response(
                {'detail': 'store not found'},
                status=status.HTTP_404_NOT_FOUND,
            )

        game = None
        if game_id:
            game = Game.objects.filter(id=game_id).first()

        capacity = None
        if capacity_raw is not None and capacity_raw != '':
            try:
                capacity = Capacity.objects.filter(id=int(capacity_raw)).first()
            except (TypeError, ValueError):
                capacity = None

        click = OutboundClick.objects.create(
            store=store,
            game=game,
            capacity=capacity,
            url=url[:1000],
        )
        return Response(
            {'id': click.id, 'ok': True},
            status=status.HTTP_201_CREATED,
        )
