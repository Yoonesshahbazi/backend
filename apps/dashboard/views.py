from datetime import timedelta

from django.contrib.auth import authenticate, get_user_model
from django.db.models import Count, F, Max, Q
from django.utils import timezone
from rest_framework import serializers, viewsets, permissions, status, views
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.decorators import action

from apps.accounts.models import Profile
from apps.catalog.launch_games import LAUNCH_GAME_IDS
from apps.catalog.models import Game
from apps.catalog.ordering import catalog_ordered, annotate_catalog_sort
from apps.common.pagination import AdminPagination
from apps.marketplace.models import Store, Offer, Capacity, SyncMeta, OutboundClick
from apps.marketplace.services_sync import run_sync_store_offers
from apps.reviews.models import StoreReview

User = get_user_model()


class IsStaffUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_staff)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class GameAdminSerializer(serializers.ModelSerializer):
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
            'created_at',
            'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at')
        extra_kwargs = {
            'id': {'required': False},
            'cover': {'required': False, 'allow_blank': True},
            'banner': {'required': False, 'allow_blank': True},
            'description': {'required': False, 'allow_blank': True},
            'platforms': {'required': False},
        }

    def create(self, validated_data):
        if not validated_data.get('id'):
            raise serializers.ValidationError({'id': 'شناسه بازی الزامی است.'})
        return super().create(validated_data)

    def update(self, instance, validated_data):
        # PK/slug must not change on update
        validated_data.pop('id', None)
        return super().update(instance, validated_data)


class StoreAdminSerializer(serializers.ModelSerializer):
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
            'is_active',
            'crawler_enabled',
            'crawler_key',
            'api_base_url',
            'store_api_url',
            'origin_url',
            'last_synced_at',
        )
        read_only_fields = ('last_synced_at',)
        extra_kwargs = {
            'url': {'required': False, 'allow_blank': True},
            'logo': {'required': False, 'allow_blank': True},
            'referral_param': {'required': False, 'allow_blank': True},
            'referral_code': {'required': False, 'allow_blank': True},
            'crawler_key': {'required': False, 'allow_blank': True},
            'api_base_url': {'required': False, 'allow_blank': True},
            'store_api_url': {'required': False, 'allow_blank': True},
            'origin_url': {'required': False, 'allow_blank': True},
        }

    def create(self, validated_data):
        # فروشگاه جدید به‌صورت پیش‌فرض عضو صف کراولر می‌شود
        if not validated_data.get('crawler_key'):
            validated_data['crawler_key'] = validated_data.get('id') or ''
        validated_data.setdefault('crawler_enabled', True)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.pop('id', None)
        return super().update(instance, validated_data)


class ReviewAdminSerializer(serializers.ModelSerializer):
    store_id = serializers.SlugRelatedField(
        source='store',
        slug_field='id',
        queryset=Store.objects.all(),
    )
    store_name = serializers.CharField(source='store.name_fa', read_only=True)
    date = serializers.CharField(source='date_label', required=False, allow_blank=True)

    class Meta:
        model = StoreReview
        fields = (
            'id',
            'store_id',
            'store_name',
            'author',
            'rating',
            'text',
            'date',
            'is_published',
            'created_at',
        )
        read_only_fields = ('created_at',)


class OfferAdminSerializer(serializers.ModelSerializer):
    game_id = serializers.SlugRelatedField(
        source='game', slug_field='id', queryset=Game.objects.all()
    )
    store_id = serializers.SlugRelatedField(
        source='store', slug_field='id', queryset=Store.objects.all()
    )
    capacity = serializers.PrimaryKeyRelatedField(queryset=Capacity.objects.all())
    game_title = serializers.CharField(source='game.title', read_only=True)
    store_name = serializers.CharField(source='store.name_fa', read_only=True)

    class Meta:
        model = Offer
        fields = (
            'id',
            'game_id',
            'game_title',
            'store_id',
            'store_name',
            'capacity',
            'price',
            'in_stock',
            'product_url',
            'product_title',
            'synced_at',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('created_at', 'updated_at', 'synced_at')

    def _attach_store_game(self, validated_data):
        from apps.marketplace.models import StoreGame

        game = validated_data.get('game')
        store = validated_data.get('store')
        if game is None or store is None:
            return validated_data
        store_game, _ = StoreGame.objects.get_or_create(
            store=store,
            game=game,
            defaults={'is_active': True},
        )
        validated_data['store_game'] = store_game
        return validated_data

    def create(self, validated_data):
        validated_data = self._attach_store_game(validated_data)
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.setdefault('game', instance.game)
        validated_data.setdefault('store', instance.store)
        validated_data = self._attach_store_game(validated_data)
        return super().update(instance, validated_data)


class LoginView(views.APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        ser = LoginSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        user = authenticate(
            username=ser.validated_data['username'],
            password=ser.validated_data['password'],
        )
        if not user or not user.is_staff:
            return Response(
                {'detail': 'نام کاربری یا رمز عبور نادرست است / دسترسی ادمین ندارید.'},
                status=status.HTTP_401_UNAUTHORIZED,
            )
        token, _ = Token.objects.get_or_create(user=user)
        return Response(
            {
                'token': token.key,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                },
            }
        )


class MeView(views.APIView):
    permission_classes = [IsStaffUser]

    def get(self, request):
        u = request.user
        return Response(
            {
                'id': u.id,
                'username': u.username,
                'email': u.email,
                'is_staff': u.is_staff,
                'is_superuser': u.is_superuser,
            }
        )


class DashboardStatsView(views.APIView):
    permission_classes = [IsStaffUser]

    def get(self, request):
        sync = SyncMeta.objects.filter(key='offers').first()
        synced_games = (
            Game.objects.filter(offers__in_stock=True).distinct().count()
        )
        launch_ids = [gid for gid in LAUNCH_GAME_IDS if Game.objects.filter(id=gid).exists()]
        launch_in_stock = (
            Game.objects.filter(id__in=launch_ids, offers__in_stock=True)
            .distinct()
            .count()
        )
        since = timezone.now() - timedelta(days=7)
        clicks_7d = OutboundClick.objects.filter(created_at__gte=since).count()
        return Response(
            {
                'games': Game.objects.count(),
                'stores': Store.objects.count(),
                'reviews': StoreReview.objects.count(),
                'offers': Offer.objects.filter(in_stock=True).count(),
                'published_reviews': StoreReview.objects.filter(is_published=True).count(),
                'users': User.objects.filter(is_staff=False).count(),
                'synced_games': synced_games,
                'launch_games': len(launch_ids),
                'launch_in_stock': launch_in_stock,
                'launch_coverage': (
                    round(100 * launch_in_stock / len(launch_ids), 1) if launch_ids else 0
                ),
                'outbound_clicks_7d': clicks_7d,
                'last_synced_at': sync.synced_at.isoformat() if sync and sync.synced_at else None,
                'sync_note': sync.note if sync else '',
            }
        )


class OutboundClickSummaryView(views.APIView):
    """Staff: outbound click totals per store for the last N days."""

    permission_classes = [IsStaffUser]

    def get(self, request):
        try:
            days = max(1, min(90, int(request.query_params.get('days') or 7)))
        except (TypeError, ValueError):
            days = 7
        since = timezone.now() - timedelta(days=days)
        qs = (
            OutboundClick.objects.filter(created_at__gte=since)
            .values('store_id', 'store__name_fa', 'store__name')
            .annotate(clicks=Count('id'))
            .order_by('-clicks')
        )
        by_store = [
            {
                'store_id': row['store_id'],
                'store_name': row['store__name_fa'] or row['store__name'],
                'clicks': row['clicks'],
            }
            for row in qs
        ]
        total = sum(r['clicks'] for r in by_store)
        return Response(
            {
                'days': days,
                'total': total,
                'by_store': by_store,
            }
        )


class SyncOffersView(views.APIView):
    """Staff-only: crawl stores and refresh Offer rows.

    Full sync can take several minutes, so it runs in a background thread
    and returns immediately. Pass game/gameId for a synchronous scoped sync.
    """

    permission_classes = [IsStaffUser]
    _lock = __import__('threading').Lock()
    _running = False

    def post(self, request):
        import threading

        game_id = request.data.get('game') or request.data.get('gameId')
        store_id = request.data.get('store') or request.data.get('storeId')
        dry_run = bool(request.data.get('dryRun') or request.data.get('dry_run'))
        missing_only = bool(
            request.data.get('missingOnly') or request.data.get('missing_only')
        )
        async_mode = request.data.get('async')
        if async_mode is None:
            # Crawl hits live stores and often exceeds HTTP/proxy timeouts —
            # always background unless explicitly forced or dry-run.
            async_mode = not dry_run

        if not async_mode:
            logs: list[str] = []

            def log(msg: str):
                logs.append(str(msg))

            try:
                summary = run_sync_store_offers(
                    game_id=game_id or None,
                    store_id=store_id or None,
                    dry_run=dry_run,
                    discover=not missing_only,
                    missing_only=missing_only,
                    log=log,
                )
            except ValueError as e:
                return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                return Response(
                    {'detail': f'Sync failed: {e}', 'logs': logs[-40:]},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR,
                )
            return Response({**summary, 'logs': logs[-80:], 'status': 'completed'})

        with SyncOffersView._lock:
            if SyncOffersView._running:
                return Response(
                    {'detail': 'همگام‌سازی قبلی هنوز در حال اجراست.', 'status': 'busy'},
                    status=status.HTTP_409_CONFLICT,
                )
            SyncOffersView._running = True

        def worker():
            import logging

            logger = logging.getLogger('apps.marketplace.sync')

            def log(msg: str):
                logger.info(msg)
                print(msg, flush=True)

            try:
                summary = run_sync_store_offers(
                    game_id=game_id or None,
                    store_id=store_id or None,
                    dry_run=dry_run,
                    discover=not missing_only,
                    missing_only=missing_only,
                    log=log,
                )
                print(f'Sync finished: {summary}', flush=True)
            except Exception as e:
                print(f'Sync failed: {e}', flush=True)
                logger.exception('Sync failed')
            finally:
                with SyncOffersView._lock:
                    SyncOffersView._running = False

        threading.Thread(target=worker, daemon=True).start()
        return Response(
            {
                'status': 'started',
                'detail': 'همگام‌سازی در پس‌زمینه شروع شد. چند دقیقه بعد آمار را رفرش کنید.',
                'missing_only': missing_only,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class GameAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = GameAdminSerializer
    pagination_class = AdminPagination
    queryset = Game.objects.all()
    lookup_field = 'id'

    def get_queryset(self):
        # Same ordering as storefront: in-stock first, then lowest price
        qs = catalog_ordered()
        q = self.request.query_params.get('q')
        console = self.request.query_params.get('console')
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(title_fa__icontains=q) | Q(id__icontains=q)
            )
        if console and console != 'all':
            qs = qs.filter(console=console)
        return qs


class StoreAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = StoreAdminSerializer
    pagination_class = AdminPagination
    queryset = Store.objects.all().order_by('name')
    lookup_field = 'id'


class ReviewAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = ReviewAdminSerializer
    pagination_class = AdminPagination
    queryset = StoreReview.objects.select_related('store').all()

    def get_queryset(self):
        qs = super().get_queryset()
        store_id = self.request.query_params.get('store')
        if store_id:
            qs = qs.filter(store_id=store_id)
        return qs


class OfferAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = OfferAdminSerializer
    pagination_class = AdminPagination
    queryset = Offer.objects.select_related('game', 'store', 'capacity').all()

    def get_queryset(self):
        qs = super().get_queryset()
        game_id = self.request.query_params.get('game')
        store_id = self.request.query_params.get('store')
        if game_id:
            qs = qs.filter(game_id=game_id)
        if store_id:
            qs = qs.filter(store_id=store_id)
        return qs


class UserAdminSerializer(serializers.ModelSerializer):
    phone = serializers.SerializerMethodField()
    token = serializers.SerializerMethodField()
    first_name = serializers.CharField(read_only=True)
    last_name = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = (
            'id',
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'is_staff',
            'is_active',
            'date_joined',
            'last_login',
            'token',
        )
        read_only_fields = fields

    def get_phone(self, obj):
        try:
            return obj.profile.phone
        except Profile.DoesNotExist:
            return ''

    def get_token(self, obj):
        token = Token.objects.filter(user=obj).first()
        return token.key if token else ''


class UserAdminViewSet(viewsets.ReadOnlyModelViewSet):
    """Registered end-users with current auth token (staff can refresh token)."""

    permission_classes = [IsStaffUser]
    serializer_class = UserAdminSerializer
    pagination_class = AdminPagination
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        qs = User.objects.all().order_by('-date_joined')
        include_staff = self.request.query_params.get('includeStaff') in (
            '1',
            'true',
            'True',
        )
        if not include_staff:
            qs = qs.filter(is_staff=False)
        q = (self.request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(username__icontains=q)
                | Q(first_name__icontains=q)
                | Q(last_name__icontains=q)
                | Q(email__icontains=q)
                | Q(profile__phone__icontains=q)
            )
        return qs.distinct()

    def list(self, request, *args, **kwargs):
        # Ensure every registered user has a token row so admin always shows one
        for user in self.filter_queryset(self.get_queryset()):
            Token.objects.get_or_create(user=user)
        return super().list(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='refresh-token')
    def refresh_token(self, request, pk=None):
        user = self.get_object()
        Token.objects.filter(user=user).delete()
        token = Token.objects.create(user=user)
        return Response(
            {
                'id': user.id,
                'username': user.username,
                'token': token.key,
                'message': 'توکن کاربر به‌روز شد.',
            }
        )


class SyncedGameAdminView(views.APIView):
    """
    Full catalog sync status — same games as the storefront.

    Includes in-stock and out-of-stock titles so admin ↔ site stay aligned.
    Ordered like the site: stock first, then lowest price.
    """

    permission_classes = [IsStaffUser]

    def get(self, request):
        q = (request.query_params.get('q') or '').strip()
        console = request.query_params.get('console') or 'all'

        qs = annotate_catalog_sort(
            Game.objects.annotate(
                offer_count=Count('offers', filter=Q(offers__in_stock=True)),
                store_count=Count(
                    'offers__store_id',
                    filter=Q(offers__in_stock=True),
                    distinct=True,
                ),
                last_synced_at=Max('offers__synced_at'),
            )
        ).order_by(
            'has_stock',
            F('min_price').asc(nulls_last=True),
            'title',
        )
        if q:
            qs = qs.filter(
                Q(title__icontains=q)
                | Q(title_fa__icontains=q)
                | Q(id__icontains=q)
            )
        if console and console != 'all':
            qs = qs.filter(console=console)

        paginator = AdminPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        games = page if page is not None else qs

        rows = []
        for g in games:
            caps = list(
                Offer.objects.filter(game=g, in_stock=True)
                .values_list('capacity_id', flat=True)
                .distinct()
                .order_by('capacity_id')
            )
            stores = list(
                Offer.objects.filter(game=g, in_stock=True)
                .values_list('store_id', flat=True)
                .distinct()
                .order_by('store_id')
            )
            rows.append(
                {
                    'id': g.id,
                    'title': g.title,
                    'title_fa': g.title_fa,
                    'console': g.console,
                    'platforms': g.platforms,
                    'cover': g.cover,
                    'offer_count': g.offer_count,
                    'store_count': g.store_count,
                    'in_stock': bool(g.offer_count),
                    'min_price': g.min_price,
                    'capacities': caps,
                    'stores': stores,
                    'last_synced_at': (
                        g.last_synced_at.isoformat() if g.last_synced_at else None
                    ),
                    'trending': g.trending,
                    'featured': g.featured,
                }
            )
        if page is not None:
            return paginator.get_paginated_response(rows)
        return Response(rows)
