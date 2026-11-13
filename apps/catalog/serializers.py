from django.db.models import Max, Q
from rest_framework import serializers
from apps.catalog.models import Game
from apps.catalog.game_stories import story_pillar_slug
from apps.marketplace.models import Store, Capacity, Offer, SyncMeta, SponsorAd
from apps.reviews.models import StoreReview
from apps.common.media_service import public_media_url


class AbsoluteMediaField(serializers.CharField):
    """CharField that expands /media/... to an absolute/CDN URL."""

    def to_representation(self, value):
        raw = super().to_representation(value)
        request = self.context.get('request')
        return public_media_url(raw or '', request=request)


class StoreSerializer(serializers.ModelSerializer):
    logo = AbsoluteMediaField(required=False, allow_blank=True)
    entry_url = serializers.SerializerMethodField()
    delivery_label = serializers.SerializerMethodField()
    liked = serializers.SerializerMethodField()
    affiliate_live = serializers.SerializerMethodField()
    show_code_on_site = serializers.SerializerMethodField()
    referral_param = serializers.SerializerMethodField()
    referral_code = serializers.SerializerMethodField()
    has_discount_code = serializers.SerializerMethodField()
    user_discount_percent = serializers.SerializerMethodField()

    class Meta:
        model = Store
        fields = (
            'id',
            'name',
            'name_fa',
            'url',
            'telegram_url',
            'instagram_url',
            'entry_url',
            'logo',
            'referral_param',
            'referral_code',
            'has_discount_code',
            'affiliate_live',
            'show_code_on_site',
            'user_discount_percent',
            'store_kind',
            'delivery_days',
            'delivery_label',
            'address',
            'likes_count',
            'liked',
        )

    def get_entry_url(self, obj):
        return obj.entry_url

    def get_delivery_label(self, obj):
        return getattr(obj, 'delivery_label', '') or ''

    def get_liked(self, obj):
        liked_ids = self.context.get('liked_store_ids')
        if liked_ids is None:
            return False
        return obj.id in liked_ids

    def get_affiliate_live(self, obj):
        return bool(getattr(obj, 'affiliate_is_live', lambda: False)())

    def get_show_code_on_site(self, obj):
        if not self.get_affiliate_live(obj):
            return False
        return bool(getattr(obj, 'show_code_on_site', False))

    def get_referral_param(self, obj):
        if not self.get_show_code_on_site(obj):
            return ''
        return (obj.referral_param or 'ref').strip() or 'ref'

    def get_referral_code(self, obj):
        # Public catalog is cached without cookies. The raw code is only
        # returned from the authenticated discount-code endpoint.
        return ''

    def get_has_discount_code(self, obj):
        if not self.get_show_code_on_site(obj):
            return False
        return bool((obj.referral_code or '').strip())

    def get_user_discount_percent(self, obj):
        if not self.get_show_code_on_site(obj):
            return 0
        try:
            return float(obj.user_discount_percent or 0)
        except (TypeError, ValueError):
            return 0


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
    cover = AbsoluteMediaField(required=False, allow_blank=True)
    banner = AbsoluteMediaField(required=False, allow_blank=True)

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
            'popular',
            'good_value',
            'newest',
            'score',
            'legal_account',
            'cover',
            'banner',
            'description',
            'best_offer',
            'available_capacities',
            'offer_count',
        )

    def to_representation(self, instance):
        data = super().to_representation(instance)
        from apps.catalog.services_titles import has_persian_script, resolve_title_fa

        fa = (data.get('title_fa') or '').strip()
        if not has_persian_script(fa):
            # Dictionary / known map only — empty when uncertain (UI shows EN).
            data['title_fa'] = resolve_title_fa(instance.title, fa) or ''
        return data

    def _stock_offers_list(self, obj):
        """In-stock offers, preferring prefetched cache to avoid N+1."""
        kind = self.context.get('store_kind')
        store_id = self.context.get('store_id') or ''
        cache = getattr(obj, '_prefetched_objects_cache', None)
        if cache is not None and 'offers' in cache:
            offers = list(obj.offers.all())
            if kind:
                offers = [
                    o
                    for o in offers
                    if getattr(getattr(o, 'store', None), 'store_kind', None) == kind
                ]
            if store_id:
                offers = [o for o in offers if o.store_id == store_id]
            return [o for o in offers if o.in_stock]
        qs = obj.offers.filter(in_stock=True).select_related('store', 'capacity')
        if kind:
            qs = qs.filter(store__store_kind=kind)
        if store_id:
            qs = qs.filter(store_id=store_id)
        return list(qs)

    def get_available_capacities(self, obj):
        caps = {
            o.capacity_id
            for o in self._stock_offers_list(obj)
            if o.capacity_id is not None
        }
        return sorted(caps, reverse=True)

    def get_offer_count(self, obj):
        return len(self._stock_offers_list(obj))

    def get_best_offer(self, obj):
        capacity = self.context.get('capacity')
        offers = self._stock_offers_list(obj)
        pool = offers
        if capacity:
            pool = [o for o in offers if o.capacity_id == capacity]
        if not pool and not capacity:
            pool = offers
        if not pool:
            return None
        offer = min(pool, key=lambda o: o.price)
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
    store_name = serializers.SerializerMethodField()
    game_id = serializers.CharField(read_only=True, allow_null=True)
    parent_id = serializers.IntegerField(read_only=True, allow_null=True)
    date = serializers.CharField(source='date_label')
    likes_count = serializers.IntegerField(read_only=True)
    dislikes_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = StoreReview
        fields = (
            'id',
            'store_id',
            'store_name',
            'game_id',
            'parent_id',
            'author',
            'text',
            'date',
            'likes_count',
            'dislikes_count',
            'created_at',
        )

    def get_store_name(self, obj):
        if not obj.store_id:
            return ''
        return obj.store.name_fa or obj.store.name or obj.store_id


class GameDetailSerializer(GameListSerializer):
    capacities = serializers.SerializerMethodField()
    selected_capacity = serializers.SerializerMethodField()
    offers = serializers.SerializerMethodField()
    reviews = serializers.SerializerMethodField()
    synced_at = serializers.SerializerMethodField()
    story_pillar_slug = serializers.SerializerMethodField()

    class Meta(GameListSerializer.Meta):
        fields = GameListSerializer.Meta.fields + (
            'capacities',
            'selected_capacity',
            'offers',
            'reviews',
            'synced_at',
            'story_pillar_slug',
        )

    def get_story_pillar_slug(self, obj):
        return story_pillar_slug(obj.id)

    def get_selected_capacity(self, obj):
        requested = self.context.get('capacity')
        available = self.get_available_capacities(obj)
        if requested and int(requested) in available:
            return int(requested)
        return available[0] if available else None

    def get_capacities(self, obj):
        available = set(self.get_available_capacities(obj))
        stock = self._stock_offers_list(obj)
        result = []
        for cap in Capacity.objects.all():
            cap_offers = [o for o in stock if o.capacity_id == cap.id]
            best = min(cap_offers, key=lambda o: o.price) if cap_offers else None
            result.append(
                {
                    'id': cap.id,
                    'label': cap.label,
                    'short': cap.short,
                    'description': cap.description,
                    'available': cap.id in available,
                    'offer_count': len(cap_offers),
                    'best_price': best.price if best else None,
                }
            )
        return result

    def get_offers(self, obj):
        selected = self.get_selected_capacity(obj)
        if not selected:
            return []
        qs = sorted(
            [o for o in self._stock_offers_list(obj) if o.capacity_id == selected],
            key=lambda o: o.price,
        )
        return OfferSerializer(qs, many=True).data

    def get_reviews(self, obj):
        # Comments for this game (top-level + replies), newest first.
        # Legacy rows without game_id: include if store has any offer on this game.
        store_ids = list({o.store_id for o in self._stock_offers_list(obj)})
        # Also include OOS stores of same kind that ever listed this game
        kind = self.context.get('store_kind')
        if kind:
            store_ids = list(
                set(store_ids)
                | set(
                    obj.offers.filter(store__store_kind=kind).values_list(
                        'store_id', flat=True
                    ).distinct()
                )
            )
        reviews = (
            StoreReview.objects.filter(is_published=True)
            .filter(Q(game_id=obj.id) | Q(game__isnull=True, store_id__in=store_ids))
            .select_related('store')
            .order_by('-created_at')
        )
        return StoreReviewSerializer(reviews, many=True).data

    def get_synced_at(self, obj):
        # Prefer freshest offer sync for this game; fall back to catalog-wide meta.
        offer_sync = (
            Offer.objects.filter(game_id=obj.id)
            .exclude(synced_at__isnull=True)
            .aggregate(latest=Max('synced_at'))
            .get('latest')
        )
        if offer_sync:
            return offer_sync.isoformat()
        meta = SyncMeta.objects.filter(key='offers').first()
        return meta.synced_at.isoformat() if meta and meta.synced_at else None

    def get_best_offer(self, obj):
        selected = self.get_selected_capacity(obj)
        self.context['capacity'] = selected
        return super().get_best_offer(obj)


class BannerSerializer(serializers.Serializer):
    id = serializers.CharField()
    kind = serializers.CharField()
    title = serializers.CharField()
    title_fa = serializers.CharField()
    banner = AbsoluteMediaField()
    label = serializers.CharField(required=False, allow_blank=True, default='')
    link_url = serializers.CharField(required=False, allow_blank=True, default='')
    store_id = serializers.CharField(required=False, allow_null=True, default=None)
    game_id = serializers.CharField(required=False, allow_null=True, default=None)
    platform = serializers.CharField(required=False, allow_blank=True, default='')
    score = serializers.IntegerField(required=False, allow_null=True, default=None)


class SponsorAdPublicSerializer(serializers.ModelSerializer):
    kind = serializers.SerializerMethodField()
    link_url = serializers.SerializerMethodField()
    banner = AbsoluteMediaField()

    class Meta:
        model = SponsorAd
        fields = (
            'id',
            'kind',
            'title',
            'title_fa',
            'banner',
            'label',
            'link_url',
            'store_id',
        )

    def get_kind(self, obj):
        return 'sponsor'

    def get_link_url(self, obj):
        return obj.effective_link


class SyncMetaSerializer(serializers.ModelSerializer):
    stores = serializers.SerializerMethodField()

    class Meta:
        model = SyncMeta
        fields = ('synced_at', 'offer_count', 'stores')

    def get_stores(self, obj):
        return list(Store.objects.filter(is_active=True).values_list('id', flat=True))
