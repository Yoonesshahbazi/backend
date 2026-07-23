from rest_framework import serializers
from apps.catalog.models import Game
from apps.marketplace.models import Store, Capacity, Offer, SyncMeta
from apps.reviews.models import StoreReview


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = (
            'id',
            'name',
            'name_fa',
            'url',
            'logo',
            'referral_param',
            'referral_code',
        )


class CapacitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Capacity
        fields = ('id', 'label', 'short', 'description')


class OfferSerializer(serializers.ModelSerializer):
    store = StoreSerializer(read_only=True)
    store_id = serializers.CharField(read_only=True)
    capacity = serializers.IntegerField(source='capacity_id', read_only=True)
    game_id = serializers.CharField(read_only=True)

    class Meta:
        model = Offer
        fields = (
            'game_id',
            'store_id',
            'store',
            'capacity',
            'price',
            'in_stock',
            'product_url',
            'product_title',
        )


class BestOfferSerializer(serializers.Serializer):
    price = serializers.IntegerField()
    store_id = serializers.CharField()
    capacity = serializers.IntegerField()
    store = StoreSerializer()
    product_url = serializers.CharField(allow_blank=True)
    product_title = serializers.CharField(allow_blank=True)
    in_stock = serializers.BooleanField()


class GameListSerializer(serializers.ModelSerializer):
    best_offer = serializers.SerializerMethodField()
    available_capacities = serializers.SerializerMethodField()
    offer_count = serializers.SerializerMethodField()

    class Meta:
        model = Game
        fields = (
            'id',
            'title',
            'title_fa',
            'console',
            'platforms',
            'release_year',
            'trending',
            'featured',
            'score',
            'legal_account',
            'cover',
            'banner',
            'description',
            'best_offer',
            'available_capacities',
            'offer_count',
        )

    def _stock_offers(self, obj):
        return obj.offers.filter(in_stock=True)

    def get_available_capacities(self, obj):
        return list(
            self._stock_offers(obj)
            .values_list('capacity_id', flat=True)
            .distinct()
            .order_by('-capacity_id')
        )

    def get_offer_count(self, obj):
        return self._stock_offers(obj).count()

    def get_best_offer(self, obj):
        capacity = self.context.get('capacity')
        qs = self._stock_offers(obj)
        if capacity:
            qs = qs.filter(capacity_id=capacity)
        offer = qs.select_related('store', 'capacity').order_by('price').first()
        if not offer and not capacity:
            offer = self._stock_offers(obj).select_related('store', 'capacity').order_by('price').first()
        if not offer:
            return None
        return {
            'price': offer.price,
            'store_id': offer.store_id,
            'capacity': offer.capacity_id,
            'store': StoreSerializer(offer.store).data,
            'product_url': offer.product_url,
            'product_title': offer.product_title,
            'in_stock': offer.in_stock,
        }


class CapacityAvailabilitySerializer(serializers.Serializer):
    id = serializers.IntegerField()
    label = serializers.CharField()
    short = serializers.CharField()
    description = serializers.CharField()
    available = serializers.BooleanField()
    offer_count = serializers.IntegerField()
    best_price = serializers.IntegerField(allow_null=True)


class StoreReviewSerializer(serializers.ModelSerializer):
    store_id = serializers.CharField(read_only=True)
    date = serializers.CharField(source='date_label')

    class Meta:
        model = StoreReview
        fields = ('id', 'store_id', 'author', 'rating', 'text', 'date')


class GameDetailSerializer(GameListSerializer):
    capacities = serializers.SerializerMethodField()
    selected_capacity = serializers.SerializerMethodField()
    offers = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    synced_at = serializers.SerializerMethodField()

    class Meta(GameListSerializer.Meta):
        fields = GameListSerializer.Meta.fields + (
            'capacities',
            'selected_capacity',
            'offers',
            'reviews',
            'synced_at',
        )

    def get_selected_capacity(self, obj):
        requested = self.context.get('capacity')
        available = self.get_available_capacities(obj)
        if requested and int(requested) in available:
            return int(requested)
        return available[0] if available else None

    def get_capacities(self, obj):
        available = set(self.get_available_capacities(obj))
        result = []
        for cap in Capacity.objects.all():
            qs = obj.offers.filter(in_stock=True, capacity=cap)
            best = qs.order_by('price').first()
            result.append(
                {
                    'id': cap.id,
                    'label': cap.label,
                    'short': cap.short,
                    'description': cap.description,
                    'available': cap.id in available,
                    'offer_count': qs.count(),
                    'best_price': best.price if best else None,
                }
            )
        return result

    def get_offers(self, obj):
        selected = self.get_selected_capacity(obj)
        if not selected:
            return []
        qs = (
            obj.offers.filter(in_stock=True, capacity_id=selected)
            .select_related('store', 'capacity')
            .order_by('price')
        )
        return OfferSerializer(qs, many=True).data

    def get_reviews(self, obj):
        reviews = StoreReview.objects.filter(is_published=True).select_related('store')
        return StoreReviewSerializer(reviews, many=True).data

    def get_synced_at(self, obj):
        meta = SyncMeta.objects.filter(key='offers').first()
        return meta.synced_at.isoformat() if meta and meta.synced_at else None

    def get_best_offer(self, obj):
        selected = self.get_selected_capacity(obj)
        self.context['capacity'] = selected
        return super().get_best_offer(obj)


class BannerSerializer(serializers.Serializer):
    game_id = serializers.CharField()
    title = serializers.CharField()
    title_fa = serializers.CharField()
    banner = serializers.CharField()
    platform = serializers.CharField()
    score = serializers.IntegerField(allow_null=True)


class SyncMetaSerializer(serializers.ModelSerializer):
    stores = serializers.SerializerMethodField()

    class Meta:
        model = SyncMeta
        fields = ('synced_at', 'offer_count', 'stores')

    def get_stores(self, obj):
        return list(Store.objects.filter(is_active=True).values_list('id', flat=True))
