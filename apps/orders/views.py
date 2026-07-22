from django.db import transaction
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.response import Response

from apps.catalog.models import Game
from apps.marketplace.models import Offer, Capacity
from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    game_id = serializers.CharField(source='game.id', read_only=True)
    game_title = serializers.CharField(source='game.title', read_only=True)
    game_title_fa = serializers.CharField(source='game.title_fa', read_only=True)
    capacity = serializers.IntegerField(source='capacity_id', read_only=True)
    store_id = serializers.SerializerMethodField()
    store_name = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = (
            'id',
            'game_id',
            'game_title',
            'game_title_fa',
            'capacity',
            'store_id',
            'store_name',
            'quantity',
            'unit_price',
            'product_title',
        )

    def get_store_id(self, obj):
        return obj.store_id

    def get_store_name(self, obj):
        return obj.store.name_fa if obj.store_id else None


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'status',
            'total_price',
            'note',
            'created_at',
            'updated_at',
            'items',
        )
        read_only_fields = fields


class CreateOrderItemSerializer(serializers.Serializer):
    game_id = serializers.CharField()
    capacity = serializers.IntegerField()


class CreateOrderSerializer(serializers.Serializer):
    items = CreateOrderItemSerializer(many=True)
    note = serializers.CharField(required=False, allow_blank=True, default='')

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError('سبد خالی است.')
        return value


class OrderViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = OrderSerializer
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        return (
            Order.objects.filter(user=self.request.user)
            .prefetch_related('items__game', 'items__store', 'items__capacity')
        )

    def create(self, request, *args, **kwargs):
        ser = CreateOrderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        items_data = ser.validated_data['items']
        note = ser.validated_data.get('note') or ''

        resolved = []
        for row in items_data:
            game_id = row['game_id']
            capacity_id = int(row['capacity'])
            try:
                game = Game.objects.get(pk=game_id)
            except Game.DoesNotExist as e:
                raise serializers.ValidationError(
                    {'items': [f'بازی یافت نشد: {game_id}']}
                ) from e
            try:
                capacity = Capacity.objects.get(pk=capacity_id)
            except Capacity.DoesNotExist as e:
                raise serializers.ValidationError(
                    {'items': [f'ظرفیت نامعتبر: {capacity_id}']}
                ) from e

            offer = (
                Offer.objects.filter(game=game, capacity=capacity, in_stock=True)
                .order_by('price')
                .select_related('store')
                .first()
            )
            if not offer:
                raise serializers.ValidationError(
                    {
                        'items': [
                            f'برای «{game.title_fa or game.title}» ظرفیت {capacity_id} قیمت موجود نیست.'
                        ]
                    }
                )
            resolved.append(
                {
                    'game': game,
                    'capacity': capacity,
                    'store': offer.store,
                    'unit_price': offer.price,
                    'product_title': offer.product_title or game.title,
                }
            )

        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                status=Order.Status.PENDING,
                total_price=sum(r['unit_price'] for r in resolved),
                note=note,
            )
            for r in resolved:
                OrderItem.objects.create(
                    order=order,
                    game=r['game'],
                    capacity=r['capacity'],
                    store=r['store'],
                    quantity=1,
                    unit_price=r['unit_price'],
                    product_title=r['product_title'][:512],
                )

        out = OrderSerializer(self.get_queryset().get(pk=order.pk))
        return Response(out.data, status=status.HTTP_201_CREATED)
