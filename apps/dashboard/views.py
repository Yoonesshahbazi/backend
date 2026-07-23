from django.contrib.auth import authenticate
from rest_framework import serializers, viewsets, permissions, status, views
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.decorators import action

from apps.catalog.models import Game
from apps.marketplace.models import Store, Offer, Capacity, SyncMeta
from apps.reviews.models import StoreReview
from apps.marketplace.services_sync import run_sync_store_offers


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


class StoreAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ('id', 'name', 'name_fa', 'url', 'is_active')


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
        return Response(
            {
                'games': Game.objects.count(),
                'stores': Store.objects.count(),
                'reviews': StoreReview.objects.count(),
                'offers': Offer.objects.filter(in_stock=True).count(),
                'published_reviews': StoreReview.objects.filter(is_published=True).count(),
                'last_synced_at': sync.synced_at.isoformat() if sync and sync.synced_at else None,
                'sync_note': sync.note if sync else '',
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
            },
            status=status.HTTP_202_ACCEPTED,
        )


class GameAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = GameAdminSerializer
    queryset = Game.objects.all().order_by('title')
    lookup_field = 'id'

    def get_queryset(self):
        qs = super().get_queryset()
        q = self.request.query_params.get('q')
        console = self.request.query_params.get('console')
        if q:
            from django.db.models import Q
            qs = qs.filter(
                Q(title__icontains=q) | Q(title_fa__icontains=q) | Q(id__icontains=q)
            )
        if console and console != 'all':
            qs = qs.filter(console=console)
        return qs


class StoreAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = StoreAdminSerializer
    queryset = Store.objects.all().order_by('name')
    lookup_field = 'id'


class ReviewAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = ReviewAdminSerializer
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
