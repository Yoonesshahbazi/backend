import hmac
import os
from datetime import timedelta

from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from django.db.models import Count, F, Max, Prefetch, Q
from django.utils import timezone
from rest_framework import mixins, serializers, viewsets, permissions, status, views
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.throttling import ScopedRateThrottle

from apps.accounts.models import Profile
from apps.catalog.launch_games import LAUNCH_GAME_IDS
from apps.catalog.models import Game
from apps.catalog.ordering import annotate_catalog_sort
from apps.common.models import BlogPost, SitePage, TrustedSite
from apps.common.pagination import AdminPagination
from apps.common.permissions import IsStaffUser
from apps.common.serializers import (
    BlogPostAdminSerializer,
    SitePageSerializer,
    TrustedSiteSerializer,
)
from apps.catalog.services_covers import repair_game_covers
from apps.common.services_blog import (
    crawl_trusted_sites,
    ensure_default_trusted_sites,
    reformat_existing_posts,
    repair_blog_covers,
)
from apps.marketplace.models import (
    Store,
    Offer,
    Capacity,
    SyncMeta,
    SyncJob,
    OutboundClick,
    SponsorAd,
    PartnerAdRequest,
    PartnershipRequest,
    TelegramCrawlChannel,
)
from apps.marketplace.serializers_telegram import TelegramCrawlChannelSerializer
from apps.marketplace.telegram_crawl.sync import (
    crawl_all_channels,
    crawl_channel,
    ensure_default_telegram_channels,
    ensure_store_for_channel,
    normalize_username,
)
from apps.marketplace.services_sponsor import (
    approve_partner_ad_request,
    reject_partner_ad_request,
    remove_partner_ad_request,
    serialize_partner_ad_request,
)
from apps.marketplace.partnership_views import unique_store_slug
from apps.marketplace.scraper.progress_io import LogBatcher, ProgressThrottler
from apps.marketplace.services_sync import (
    KIND_OFFERS,
    KIND_OFFERS_STORE,
    OFFER_SYNC_KINDS,
    active_job_for_store,
    run_discovery_only,
    run_queued_store_sync,
    run_sync_store_offers,
    stop_active_offer_jobs,
    stop_offer_job,
)
from apps.reviews.models import ReviewVote, StoreReview

User = get_user_model()


def _crawl_trigger_token_ok(request) -> bool:
    """Allow bot/cron to POST sync via CRAWL_TRIGGER_TOKEN header/body."""
    expected = (os.environ.get('CRAWL_TRIGGER_TOKEN') or '').strip()
    if not expected:
        return False
    got = (
        request.headers.get('X-Crawl-Trigger-Token')
        or request.META.get('HTTP_X_CRAWL_TRIGGER_TOKEN')
        or ''
    ).strip()
    if not got and hasattr(request, 'data'):
        got = str(request.data.get('token') or request.data.get('crawlTriggerToken') or '').strip()
    if not got:
        return False
    return hmac.compare_digest(got, expected)


class IsStaffOrCrawlTrigger(permissions.BasePermission):
    """Staff session/token, or matching CRAWL_TRIGGER_TOKEN for sync endpoints."""

    def has_permission(self, request, view):
        if IsStaffUser().has_permission(request, view):
            return True
        return _crawl_trigger_token_ok(request)


def _media_durable_flag() -> bool:
    try:
        from apps.common.media_service import is_durable_media

        return bool(is_durable_media())
    except Exception:
        return False


def _media_storage_kind() -> str:
    try:
        from apps.common.media_service import storage_kind

        return storage_kind()
    except Exception:
        return 'unknown'


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class GameAdminSerializer(serializers.ModelSerializer):
    in_stock = serializers.SerializerMethodField()
    in_stock_capacities = serializers.SerializerMethodField()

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
            'in_stock',
            'in_stock_capacities',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'created_at',
            'updated_at',
            'in_stock',
            'in_stock_capacities',
        )
        extra_kwargs = {
            'id': {'required': False},
            'cover': {'required': False, 'allow_blank': True},
            'banner': {'required': False, 'allow_blank': True},
            'description': {'required': False, 'allow_blank': True},
            'platforms': {'required': False},
        }

    def _in_stock_offers(self, obj):
        cached = getattr(obj, '_in_stock_offers', None)
        if cached is not None:
            return cached
        return list(
            obj.offers.filter(in_stock=True).only('id', 'game_id', 'capacity_id')
        )

    def get_in_stock(self, obj):
        return bool(self._in_stock_offers(obj))

    def get_in_stock_capacities(self, obj):
        return sorted(
            {int(o.capacity_id) for o in self._in_stock_offers(obj) if o.capacity_id}
        )

    def validate(self, attrs):
        attrs = super().validate(attrs)
        from apps.catalog.services_titles import has_persian_script, resolve_title_fa

        title = (attrs.get('title') or getattr(self.instance, 'title', '') or '').strip()
        title_fa = (attrs.get('title_fa') if 'title_fa' in attrs else None)
        if title_fa is None and self.instance is not None:
            title_fa = self.instance.title_fa
        title_fa = (title_fa or '').strip()

        if not title_fa or not has_persian_script(title_fa):
            resolved = resolve_title_fa(title, title_fa, translate=True)
            if has_persian_script(resolved):
                attrs['title_fa'] = resolved
            elif not title_fa:
                raise serializers.ValidationError(
                    {
                        'title_fa': (
                            'عنوان فارسی الزامی است و باید حداقل یک حرف فارسی داشته باشد.'
                        )
                    }
                )
            else:
                raise serializers.ValidationError(
                    {
                        'title_fa': (
                            'عنوان فارسی باید شامل حروف فارسی باشد '
                            '(فقط کپی عنوان انگلیسی کافی نیست).'
                        )
                    }
                )
        return attrs

    def create(self, validated_data):
        if not validated_data.get('id'):
            raise serializers.ValidationError({'id': 'شناسه بازی الزامی است.'})
        game = super().create(validated_data)
        # Auto-fill story from Steam / PS Store / Wikipedia when empty.
        if not (game.description or '').strip():
            try:
                from apps.catalog.services_descriptions import ensure_game_description

                ensure_game_description(game)
                game.refresh_from_db(fields=['description'])
            except Exception:
                pass
        try:
            from apps.catalog.services_titles import ensure_game_title_fa

            ensure_game_title_fa(game, save=True)
        except Exception:
            pass
        return game

    def update(self, instance, validated_data):
        # PK/slug must not change on update
        validated_data.pop('id', None)
        game = super().update(instance, validated_data)
        if not (game.description or '').strip():
            try:
                from apps.catalog.services_descriptions import ensure_game_description

                ensure_game_description(game)
                game.refresh_from_db(fields=['description'])
            except Exception:
                pass
        try:
            from apps.catalog.services_titles import ensure_game_title_fa

            ensure_game_title_fa(game, save=True)
        except Exception:
            pass
        return game


class StoreAdminSerializer(serializers.ModelSerializer):
    entry_url = serializers.SerializerMethodField()
    telegram_channel_id = serializers.SerializerMethodField()
    telegram_channel_username = serializers.CharField(
        required=False, allow_blank=True, write_only=False
    )
    telegram_channel_enabled = serializers.BooleanField(required=False, default=True)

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
            'affiliate_enabled',
            'show_code_on_site',
            'user_discount_percent',
            'commission_percent',
            'hold_days',
            'contract_status',
            'settlement_notes',
            'postback_secret',
            'is_active',
            'store_kind',
            'delivery_days',
            'address',
            'likes_count',
            'crawler_enabled',
            'crawler_key',
            'api_base_url',
            'store_api_url',
            'origin_url',
            'last_synced_at',
            'last_crawl_status',
            'last_crawl_note',
            'last_crawl_at',
            'telegram_channel_id',
            'telegram_channel_username',
            'telegram_channel_enabled',
        )
        read_only_fields = (
            'last_synced_at',
            'last_crawl_status',
            'last_crawl_note',
            'last_crawl_at',
            'entry_url',
            'likes_count',
            'telegram_channel_id',
        )
        extra_kwargs = {
            'url': {'required': False, 'allow_blank': True},
            'telegram_url': {'required': False, 'allow_blank': True},
            'instagram_url': {'required': False, 'allow_blank': True},
            'logo': {'required': False, 'allow_blank': True},
            'referral_param': {'required': False, 'allow_blank': True},
            'referral_code': {'required': False, 'allow_blank': True},
            'affiliate_enabled': {'required': False},
            'show_code_on_site': {'required': False},
            'user_discount_percent': {'required': False},
            'commission_percent': {'required': False},
            'hold_days': {'required': False},
            'contract_status': {'required': False},
            'settlement_notes': {'required': False, 'allow_blank': True},
            'postback_secret': {'required': False, 'allow_blank': True},
            'crawler_key': {'required': False, 'allow_blank': True},
            'api_base_url': {'required': False, 'allow_blank': True},
            'store_api_url': {'required': False, 'allow_blank': True},
            'origin_url': {'required': False, 'allow_blank': True},
            'delivery_days': {'required': False, 'allow_null': True},
            'address': {'required': False, 'allow_blank': True},
        }

    def get_entry_url(self, obj):
        return obj.entry_url

    def get_telegram_channel_id(self, obj):
        ch = getattr(obj, 'telegram_channel', None)
        return ch.id if ch else None

    def to_representation(self, instance):
        data = super().to_representation(instance)
        ch = getattr(instance, 'telegram_channel', None)
        if ch is not None:
            data['telegram_channel_id'] = ch.id
            data['telegram_channel_username'] = ch.username or ''
            data['telegram_channel_enabled'] = bool(ch.enabled)
        else:
            data['telegram_channel_id'] = None
            data['telegram_channel_username'] = ''
            data['telegram_channel_enabled'] = True
        return data

    def _sync_telegram_channel(self, store, username, enabled=True):
        from apps.marketplace.telegram_crawl.sync import (
            ensure_store_for_channel,
            normalize_username,
        )

        user = normalize_username(username or '')
        if not user:
            return None
        title = (store.name_fa or store.name or user)[:160]
        tg_url = f'https://t.me/{user}'
        if not (store.telegram_url or '').strip():
            store.telegram_url = tg_url
            store.save(update_fields=['telegram_url'])
        if not (store.url or '').strip():
            store.url = tg_url
            store.save(update_fields=['url'])

        channel = getattr(store, 'telegram_channel', None)
        if channel is None:
            channel = TelegramCrawlChannel.objects.filter(username=user).first()
        if channel is None:
            channel = TelegramCrawlChannel(
                username=user,
                title=title,
                enabled=bool(enabled),
                store=store,
            )
            channel.save()
        else:
            channel.username = user
            channel.title = title
            channel.enabled = bool(enabled)
            channel.store = store
            channel.save(
                update_fields=['username', 'title', 'enabled', 'store', 'updated_at']
            )
        ensure_store_for_channel(channel)
        return channel

    def _normalize_crawl_flags(self, validated_data, instance=None):
        kind = validated_data.get(
            'store_kind',
            getattr(instance, 'store_kind', Store.KIND_ONLINE),
        )
        if kind == Store.KIND_PHYSICAL:
            validated_data['crawler_enabled'] = False
            validated_data.setdefault('crawler_key', '')
        else:
            if not validated_data.get('crawler_key'):
                sid = validated_data.get('id') or getattr(instance, 'id', '') or ''
                if sid:
                    validated_data['crawler_key'] = sid
            # Fill origin from url when missing
            origin = (validated_data.get('origin_url') or '').strip()
            url = (validated_data.get('url') or getattr(instance, 'url', '') or '').strip()
            if not origin and url:
                validated_data['origin_url'] = url
            if not (validated_data.get('api_base_url') or getattr(instance, 'api_base_url', '')):
                origin_final = (
                    validated_data.get('origin_url')
                    or getattr(instance, 'origin_url', '')
                    or url
                ).rstrip('/')
                if origin_final:
                    if not origin_final.startswith('http'):
                        origin_final = f'https://{origin_final}'
                    validated_data.setdefault(
                        'api_base_url',
                        f'{origin_final}/wp-json/wp/v2/product',
                    )
                    validated_data.setdefault(
                        'store_api_url',
                        f'{origin_final}/wp-json/wc/store/v1/products',
                    )
        return validated_data

    def create(self, validated_data):
        channel_username = validated_data.pop('telegram_channel_username', None)
        channel_enabled = validated_data.pop('telegram_channel_enabled', True)
        validated_data.setdefault('crawler_enabled', True)
        validated_data = self._normalize_crawl_flags(validated_data)
        store = super().create(validated_data)
        if store.store_kind == Store.KIND_PHYSICAL and channel_username:
            self._sync_telegram_channel(store, channel_username, channel_enabled)
        return store

    def update(self, instance, validated_data):
        validated_data.pop('id', None)
        channel_username = validated_data.pop('telegram_channel_username', None)
        channel_enabled = validated_data.pop(
            'telegram_channel_enabled',
            getattr(getattr(instance, 'telegram_channel', None), 'enabled', True),
        )
        validated_data = self._normalize_crawl_flags(validated_data, instance)
        store = super().update(instance, validated_data)
        if store.store_kind == Store.KIND_PHYSICAL and channel_username is not None:
            if str(channel_username).strip():
                self._sync_telegram_channel(store, channel_username, channel_enabled)
        return store


class ReviewAdminSerializer(serializers.ModelSerializer):
    store_id = serializers.SlugRelatedField(
        source='store',
        slug_field='id',
        queryset=Store.objects.all(),
    )
    store_name = serializers.CharField(source='store.name_fa', read_only=True)
    game_id = serializers.SlugRelatedField(
        source='game',
        slug_field='id',
        queryset=Game.objects.all(),
        required=False,
        allow_null=True,
    )
    game_title = serializers.SerializerMethodField()
    parent_id = serializers.PrimaryKeyRelatedField(
        source='parent',
        queryset=StoreReview.objects.all(),
        required=False,
        allow_null=True,
    )
    user_id = serializers.IntegerField(read_only=True, allow_null=True)
    username = serializers.SerializerMethodField()
    reply_count = serializers.SerializerMethodField()
    date = serializers.CharField(source='date_label', required=False, allow_blank=True)

    class Meta:
        model = StoreReview
        fields = (
            'id',
            'store_id',
            'store_name',
            'game_id',
            'game_title',
            'parent_id',
            'user_id',
            'username',
            'author',
            'rating',
            'text',
            'date',
            'likes_count',
            'dislikes_count',
            'reply_count',
            'is_published',
            'created_at',
        )
        read_only_fields = (
            'created_at',
            'likes_count',
            'dislikes_count',
            'reply_count',
            'user_id',
            'username',
            'game_title',
        )
        extra_kwargs = {
            'rating': {'required': False},
        }

    def get_game_title(self, obj):
        return obj.game.title if obj.game_id else ''

    def get_username(self, obj):
        return obj.user.username if obj.user_id else ''

    def get_reply_count(self, obj):
        cached = getattr(obj, 'reply_count', None)
        if cached is not None:
            return cached
        return obj.replies.count()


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
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        from apps.common.auth_cookies import SCOPE_ADMIN, set_auth_cookie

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
        resp = Response(
            {
                'ok': True,
                'auth': 'cookie',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'is_staff': user.is_staff,
                    'is_superuser': user.is_superuser,
                },
            }
        )
        set_auth_cookie(resp, SCOPE_ADMIN, token.key)
        return resp


class LogoutView(views.APIView):
    permission_classes = [IsStaffUser]

    def post(self, request):
        from apps.common.auth_cookies import SCOPE_ADMIN, clear_auth_cookie

        Token.objects.filter(user=request.user).delete()
        resp = Response({'detail': 'خروج انجام شد.'})
        clear_auth_cookie(resp, SCOPE_ADMIN)
        return resp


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
        clicks_7d = OutboundClick.objects.filter(
            created_at__gte=since,
            status__in=OutboundClick.counted_statuses(),
        ).count()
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
                'successful_invites': Profile.objects.filter(referred_by__isnull=False).count(),
                'review_votes': ReviewVote.objects.count(),
                'media_durable': _media_durable_flag(),
                'media_storage': _media_storage_kind(),
                'last_synced_at': sync.synced_at.isoformat() if sync and sync.synced_at else None,
                'sync_note': sync.note if sync else '',
            }
        )


class OutboundClickSummaryView(views.APIView):
    """Staff: outbound click totals + recent attributed users (all stores)."""

    permission_classes = [IsStaffUser]

    def get(self, request):
        from apps.marketplace.click_summary import build_outbound_click_summary

        try:
            days = int(request.query_params.get('days') or 7)
        except (TypeError, ValueError):
            days = 7
        try:
            recent_limit = int(request.query_params.get('limit') or 50)
        except (TypeError, ValueError):
            recent_limit = 50
        return Response(
            build_outbound_click_summary(days=days, limit=recent_limit, store=None)
        )


class SyncOffersView(views.APIView):
    """Staff-only: crawl stores and refresh Offer rows.

    Full sync runs as a durable SyncJob (progress via GET).
    Pass game/gameId + async=false for a synchronous scoped sync.
    """

    permission_classes = [IsStaffUser]
    # If a worker dies mid-crawl, job stays "running" forever without this.
    STALE_MINUTES = 25

    @classmethod
    def _reap_stale_jobs(cls) -> int:
        from apps.marketplace.services_sync import reap_stale_offer_jobs

        return reap_stale_offer_jobs(cls.STALE_MINUTES)

    def get(self, request):
        self._reap_stale_jobs()
        job_id = request.query_params.get('job') or request.query_params.get('id')
        if job_id:
            job = SyncJob.objects.filter(
                pk=job_id, kind__in=OFFER_SYNC_KINDS
            ).first()
            if not job:
                return Response({'detail': 'Job not found'}, status=status.HTTP_404_NOT_FOUND)
            payload = self._job_payload(job)
            payload['active_jobs'] = self._active_jobs_payload()
            return Response(payload)

        job = (
            SyncJob.objects.filter(kind=KIND_OFFERS)
            .order_by('-created_at')
            .first()
        )
        if not job:
            meta = SyncMeta.objects.filter(key='offers').first()
            return Response(
                {
                    'status': 'idle',
                    'detail': 'هنوز همگام‌سازی‌ای ثبت نشده است.',
                    'last_synced_at': (
                        meta.synced_at.isoformat() if meta and meta.synced_at else None
                    ),
                    'offer_count': meta.offer_count if meta else 0,
                    'active_jobs': self._active_jobs_payload(),
                }
            )
        payload = self._job_payload(job)
        payload['active_jobs'] = self._active_jobs_payload()
        return Response(payload)

    @staticmethod
    def _job_payload(job: SyncJob) -> dict:
        prog = (job.params or {}).get('progress') or {}
        pct = prog.get('progress_pct')
        eta = prog.get('eta_seconds')
        phase = prog.get('phase') or 'idle'

        if pct is None:
            pct = 0
            if job.status == SyncJob.STATUS_RUNNING:
                if job.total_games:
                    pct = round(100 * job.done_games / max(job.total_games, 1), 1)
                    phase = phase if phase != 'idle' else 'syncing'
                else:
                    phase = phase if phase != 'idle' else 'discovering'
            elif job.status == SyncJob.STATUS_COMPLETED:
                pct = 100
                phase = 'completed'
            elif job.status == SyncJob.STATUS_FAILED:
                phase = 'failed'
            elif job.status == SyncJob.STATUS_PENDING:
                phase = 'pending'
        elif job.status == SyncJob.STATUS_COMPLETED:
            pct = 100
            phase = 'completed'
            eta = 0
        elif job.status == SyncJob.STATUS_FAILED:
            phase = 'failed'
        elif job.status == SyncJob.STATUS_PENDING and phase == 'idle':
            phase = 'pending'

        params = job.params or {}
        return {
            'id': job.id,
            'status': job.status,
            'phase': phase,
            'kind': job.kind,
            'started_at': job.started_at.isoformat() if job.started_at else None,
            'finished_at': job.finished_at.isoformat() if job.finished_at else None,
            'total_games': job.total_games,
            'done_games': job.done_games,
            'progress_pct': pct,
            'eta_seconds': eta,
            'discover_index': prog.get('discover_index'),
            'discover_total': prog.get('discover_total'),
            'done_stores': prog.get('done_stores'),
            'total_stores': prog.get('total_stores'),
            'current_game': job.current_game,
            'params': params,
            'summary': job.summary or {},
            'error': job.error or '',
            'log_tail': (job.log_tail or '')[-4000:],
            'store_id': params.get('store_id') or None,
            'isolated_store': bool(
                params.get('isolated_store') or job.kind == KIND_OFFERS_STORE
            ),
            'source': params.get('source') or '',
        }

    @classmethod
    def _active_jobs_payload(cls) -> list:
        qs = SyncJob.objects.filter(
            kind__in=OFFER_SYNC_KINDS,
            status__in=(SyncJob.STATUS_PENDING, SyncJob.STATUS_RUNNING),
        ).order_by('-created_at')
        return [cls._job_payload(j) for j in qs]

    def _cancel_job(self, request):
        job_id = (
            request.data.get('job')
            or request.data.get('jobId')
            or request.data.get('job_id')
        )
        store_id = (
            request.data.get('store')
            or request.data.get('storeId')
            or request.data.get('store_id')
        )
        job = stop_offer_job(job_id) if job_id else None
        if not job and store_id:
            busy = active_job_for_store(store_id)
            if not busy:
                from apps.marketplace.services_sync import job_store_id

                for candidate in SyncJob.objects.filter(
                    kind=KIND_OFFERS,
                    status__in=(SyncJob.STATUS_PENDING, SyncJob.STATUS_RUNNING),
                ).order_by('-created_at'):
                    if job_store_id(candidate) == str(store_id).strip():
                        busy = candidate
                        break
            if busy:
                job = stop_offer_job(busy.id)
        if not job:
            return Response(
                {'detail': 'جاب کراول یافت نشد.'},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {
                'status': 'cancelled',
                'detail': 'کراول متوقف شد.',
                'job_id': job.id,
                'job': self._job_payload(job),
            }
        )

    @staticmethod
    def _persist_progress(job_id: int, payload: dict) -> None:
        from django.db import close_old_connections

        close_old_connections()
        j = SyncJob.objects.filter(pk=job_id).first()
        if not j:
            return
        if j.status in (SyncJob.STATUS_FAILED, SyncJob.STATUS_COMPLETED):
            return
        j.status = payload.get('status') or j.status
        if 'total_games' in payload:
            j.total_games = int(payload.get('total_games') or 0)
        if 'done_games' in payload:
            j.done_games = int(payload.get('done_games') or 0)
        if 'current_game' in payload:
            j.current_game = str(payload.get('current_game') or '')[:255]
        if payload.get('summary'):
            j.summary = payload['summary']
        params = dict(j.params or {})
        prev = params.get('progress') or {}
        params['progress'] = {
            'phase': payload.get('phase') or prev.get('phase'),
            'progress_pct': payload.get('progress_pct'),
            'eta_seconds': payload.get('eta_seconds'),
            'discover_index': payload.get('discover_index'),
            'discover_total': payload.get('discover_total'),
            'done_stores': payload.get('done_stores'),
            'total_stores': payload.get('total_stores'),
        }
        j.params = params
        j.save(
            update_fields=[
                'status',
                'total_games',
                'done_games',
                'current_game',
                'summary',
                'params',
                'updated_at',
            ]
        )

    def post(self, request):
        import threading

        self._reap_stale_jobs()

        if bool(request.data.get('cancel')):
            return self._cancel_job(request)

        game_id = (
            request.data.get('game')
            or request.data.get('gameId')
            or request.data.get('game_id')
        )
        store_id = (
            request.data.get('store')
            or request.data.get('storeId')
            or request.data.get('store_id')
        )
        dry_run = bool(request.data.get('dryRun') or request.data.get('dry_run'))
        missing_only = bool(
            request.data.get('missingOnly') or request.data.get('missing_only')
        )
        discover_only = bool(
            request.data.get('discoverOnly') or request.data.get('discover_only')
        )
        # Full/price sync: discovery off by default (separate discoverOnly / cron).
        discover = bool(request.data.get('discover'))
        force = bool(request.data.get('force'))
        skip_fresh = request.data.get('skipFreshHours')
        if skip_fresh is None:
            skip_fresh = request.data.get('skip_fresh_hours')
        async_mode = request.data.get('async')
        if async_mode is None:
            async_mode = not dry_run

        # Physical stores are never crawl targets — partner manages inventory.
        target = None
        if store_id:
            target = Store.objects.filter(pk=store_id).first()
            if not target:
                return Response(
                    {'detail': 'فروشگاه یافت نشد.'},
                    status=status.HTTP_404_NOT_FOUND,
                )
            if target.store_kind == Store.KIND_PHYSICAL:
                return Response(
                    {
                        'detail': (
                            'فروشگاه حضوری وارد سیستم کراول نمی‌شود. '
                            'به‌روزرسانی قیمت، موجودی و ظرفیت بازی‌ها بر عهده '
                            'خود فروشنده و از طریق پنل پارتنر (اکسل) است.'
                        ),
                        'store_id': target.id,
                        'store_kind': target.store_kind,
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Admin "sync all" / missing → store queue. Scoped game/store → single run.
        use_queue = (
            not discover_only
            and not game_id
            and not store_id
            and not dry_run
        )
        # Button «کراول» on one shop: own job, not the 40-store queue / cron lock.
        isolated_store = bool(store_id and not game_id and not discover_only and not use_queue)
        if isolated_store:
            skip_fresh = 0

        if force:
            stop_active_offer_jobs()

        if isolated_store:
            busy = active_job_for_store(store_id)
            if busy:
                return Response(
                    {
                        'detail': (
                            'کراول همین فروشگاه هنوز در حال اجراست. '
                            'اگر گیر کرده، با force دوباره بزنید.'
                        ),
                        'status': 'busy',
                        'job': self._job_payload(busy),
                        'active_jobs': self._active_jobs_payload(),
                    },
                    status=status.HTTP_409_CONFLICT,
                )
        else:
            busy_qs = SyncJob.objects.filter(
                kind=KIND_OFFERS,
                status__in=(SyncJob.STATUS_PENDING, SyncJob.STATUS_RUNNING),
            )
            if busy_qs.exists():
                busy = busy_qs.order_by('-created_at').first()
                return Response(
                    {
                        'detail': 'همگام‌سازی قبلی هنوز در حال اجراست. اگر گیر کرده، با force دوباره بزنید.',
                        'status': 'busy',
                        'job': self._job_payload(busy) if busy else None,
                        'active_jobs': self._active_jobs_payload(),
                    },
                    status=status.HTTP_409_CONFLICT,
                )

        if not async_mode:
            logs: list[str] = []

            def log(msg: str):
                logs.append(str(msg))

            try:
                if discover_only:
                    summary = run_discovery_only(
                        store_id=store_id or None, log=log
                    )
                elif use_queue:
                    summary = run_queued_store_sync(
                        missing_only=missing_only,
                        discover=discover,
                        skip_fresh_hours=float(skip_fresh or 0),
                        max_workers=2,
                        log=log,
                    )
                else:
                    summary = run_sync_store_offers(
                        game_id=game_id or None,
                        store_id=store_id or None,
                        dry_run=dry_run,
                        discover=discover,
                        missing_only=missing_only,
                        skip_fresh_hours=float(skip_fresh or 0),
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

        job = SyncJob.objects.create(
            kind=KIND_OFFERS_STORE if isolated_store else KIND_OFFERS,
            status=SyncJob.STATUS_PENDING,
            params={
                'game_id': game_id or None,
                'store_id': store_id or None,
                'dry_run': dry_run,
                'missing_only': missing_only,
                'discover': discover,
                'discover_only': discover_only,
                'use_queue': use_queue,
                'isolated_store': isolated_store,
                'skip_fresh_hours': float(skip_fresh or 0),
            },
        )

        def worker(job_id: int):
            import logging

            from django.db import close_old_connections
            from django.utils import timezone as dj_tz

            logger = logging.getLogger('apps.marketplace.sync')
            close_old_connections()
            job_row = SyncJob.objects.filter(pk=job_id).first()
            if not job_row:
                return
            job_row.status = SyncJob.STATUS_RUNNING
            job_row.started_at = dj_tz.now()
            job_row.save(update_fields=['status', 'started_at', 'updated_at'])

            def flush_log(chunk: str):
                logger.info(chunk)
                print(chunk, flush=True)
                try:
                    close_old_connections()
                    j = SyncJob.objects.filter(pk=job_id).first()
                    if j:
                        j.append_log(chunk)
                        j.save(update_fields=['log_tail', 'updated_at'])
                except Exception:
                    pass

            log_batch = LogBatcher(flush_log, min_seconds=12.0, max_lines=20)

            def log(msg: str):
                print(msg, flush=True)
                log_batch(msg)

            on_progress = ProgressThrottler(
                lambda payload: SyncOffersView._persist_progress(job_id, payload),
                min_seconds=12.0,
                min_pct_delta=4.0,
            )

            def cancel_check(_id=job_id):
                close_old_connections()
                st = (
                    SyncJob.objects.filter(pk=_id)
                    .values_list('status', flat=True)
                    .first()
                )
                return st == SyncJob.STATUS_FAILED

            try:
                if discover_only:
                    summary = run_discovery_only(
                        store_id=store_id or None,
                        log=log,
                        progress=on_progress,
                    )
                elif use_queue:
                    summary = run_queued_store_sync(
                        missing_only=missing_only,
                        discover=discover,
                        skip_fresh_hours=float(skip_fresh or 0),
                        max_workers=2,
                        log=log,
                        progress=on_progress,
                        cancel_check=cancel_check,
                    )
                else:
                    summary = run_sync_store_offers(
                        game_id=game_id or None,
                        store_id=store_id or None,
                        dry_run=dry_run,
                        discover=discover,
                        missing_only=missing_only,
                        skip_fresh_hours=float(skip_fresh or 0),
                        log=log,
                        progress=on_progress,
                        cancel_check=cancel_check,
                    )
                log_batch.close()
                close_old_connections()
                j = SyncJob.objects.filter(pk=job_id).first()
                if j and j.status == SyncJob.STATUS_FAILED:
                    return
                if j:
                    j.status = SyncJob.STATUS_COMPLETED
                    j.finished_at = dj_tz.now()
                    j.summary = summary
                    j.current_game = ''
                    j.done_games = j.total_games or j.done_games
                    params = dict(j.params or {})
                    params['progress'] = {
                        'phase': 'completed',
                        'progress_pct': 100,
                        'eta_seconds': 0,
                        'done_stores': summary.get('stores_done')
                        or (params.get('progress') or {}).get('done_stores'),
                        'total_stores': (params.get('progress') or {}).get(
                            'total_stores'
                        ),
                    }
                    j.params = params
                    j.save(
                        update_fields=[
                            'status',
                            'finished_at',
                            'summary',
                            'current_game',
                            'done_games',
                            'params',
                            'updated_at',
                        ]
                    )
                print(f'Sync finished: {summary}', flush=True)
            except Exception as e:
                log_batch.close()
                close_old_connections()
                j = SyncJob.objects.filter(pk=job_id).first()
                if j and j.status == SyncJob.STATUS_FAILED:
                    print(f'Sync cancelled: {e}', flush=True)
                    return
                print(f'Sync failed: {e}', flush=True)
                logger.exception('Sync failed')
                if j:
                    j.status = SyncJob.STATUS_FAILED
                    j.finished_at = dj_tz.now()
                    j.error = str(e)[:2000]
                    j.save(
                        update_fields=['status', 'finished_at', 'error', 'updated_at']
                    )

        threading.Thread(target=worker, args=(job.id,), daemon=True).start()
        if isolated_store:
            store_label = (target.name_fa or target.name or store_id) if target else store_id
            detail = f'کراول تکی فروشگاه «{store_label}» شروع شد.'
        elif discover_only:
            detail = 'کشف بازی‌های جدید در پس‌زمینه شروع شد.'
        elif use_queue:
            detail = 'همگام‌سازی صف فروشگاه‌ها در پس‌زمینه شروع شد.'
        else:
            detail = 'همگام‌سازی در پس‌زمینه شروع شد.'
        return Response(
            {
                'status': 'started',
                'detail': detail,
                'job_id': job.id,
                'job': self._job_payload(job),
                'missing_only': missing_only,
                'use_queue': use_queue,
                'isolated_store': isolated_store,
                'store_id': store_id or None,
                'discover_only': discover_only,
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
        qs = (
            Game.objects.all()
            .prefetch_related(
                Prefetch(
                    'offers',
                    queryset=Offer.objects.filter(in_stock=True).only(
                        'id', 'game_id', 'capacity_id'
                    ),
                    to_attr='_in_stock_offers',
                )
            )
            .order_by('-updated_at', 'title')
        )
        q = self.request.query_params.get('q')
        console = self.request.query_params.get('console')
        kind = (
            self.request.query_params.get('store_kind')
            or self.request.query_params.get('kind')
            or ''
        ).strip().lower()
        if q:
            qs = qs.filter(
                Q(title__icontains=q) | Q(title_fa__icontains=q) | Q(id__icontains=q)
            )
        if console and console != 'all':
            qs = qs.filter(console=console)
        if kind in ('online', 'physical'):
            qs = qs.filter(offers__store__store_kind=kind).distinct()
        return qs


class StoreAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = StoreAdminSerializer
    pagination_class = AdminPagination
    queryset = Store.objects.select_related('telegram_channel').all().order_by('name')
    lookup_field = 'id'

    def get_queryset(self):
        qs = super().get_queryset()
        kind = (self.request.query_params.get('kind') or '').strip().lower()
        if kind in ('online', 'physical'):
            qs = qs.filter(store_kind=kind)
        active = self.request.query_params.get('isActive') or self.request.query_params.get(
            'is_active'
        )
        if active in ('1', 'true', 'True'):
            qs = qs.filter(is_active=True)
        elif active in ('0', 'false', 'False'):
            qs = qs.filter(is_active=False)
        return qs

    @action(detail=True, methods=['get'], url_path='affiliate-agreement')
    def affiliate_agreement(self, request, id=None):
        """Preview contract markdown filled from this store's dynamic affiliate fields."""
        from apps.marketplace.affiliate_contract import render_store_agreement

        store = self.get_object()
        start = (request.query_params.get('start') or '').strip() or '—'
        text = render_store_agreement(store, contract_start_date=start)
        return Response({'markdown': text, 'storeId': store.id})


class PartnershipAdminSerializer(serializers.ModelSerializer):
    created_store_id = serializers.SerializerMethodField()

    class Meta:
        model = PartnershipRequest
        fields = (
            'id',
            'kind',
            'representative_name',
            'phone',
            'store_name',
            'website',
            'telegram_channel',
            'postal_address',
            'delivery_days',
            'consoles',
            'terms_accepted',
            'status',
            'notes',
            'created_store_id',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('terms_accepted', 'created_at', 'updated_at', 'created_store_id')

    def get_created_store_id(self, obj):
        return obj.created_store_id or None


class PartnershipAdminViewSet(viewsets.ModelViewSet):
    """Staff: partnership leads — list/edit + activate → Store."""

    permission_classes = [IsStaffUser]
    serializer_class = PartnershipAdminSerializer
    pagination_class = AdminPagination
    http_method_names = ['get', 'patch', 'put', 'post', 'head', 'options']
    queryset = PartnershipRequest.objects.select_related('created_store').all()

    def get_queryset(self):
        qs = super().get_queryset()
        kind = (self.request.query_params.get('kind') or '').strip().lower()
        status_q = (self.request.query_params.get('status') or '').strip().lower()
        if kind in ('online', 'physical'):
            qs = qs.filter(kind=kind)
        if status_q:
            qs = qs.filter(status=status_q)
        q = (self.request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(store_name__icontains=q)
                | Q(representative_name__icontains=q)
                | Q(phone__icontains=q)
                | Q(website__icontains=q)
                | Q(telegram_channel__icontains=q)
            )
        return qs

    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        """
        Activate partnership → ensure Store exists in active list.

        Idempotent: if already activated, re-sync kind/flags and return 200
        with a clear success message (UI must show status, not a silent 400).
        Optional body.kind overrides partnership kind before activation
        (e.g. convert online → physical).
        """
        from django.utils.text import slugify as dj_slugify

        req = self.get_object()
        kind_override = (request.data.get('kind') or '').strip().lower()
        if kind_override in (
            PartnershipRequest.KIND_ONLINE,
            PartnershipRequest.KIND_PHYSICAL,
        ):
            req.kind = kind_override
            req.save(update_fields=['kind', 'updated_at'])

        is_online = req.kind == PartnershipRequest.KIND_ONLINE
        target_kind = Store.KIND_ONLINE if is_online else Store.KIND_PHYSICAL
        website = (req.website or '').strip()
        tg_user = normalize_username(getattr(req, 'telegram_channel', '') or '')
        if tg_user and getattr(req, 'telegram_channel', '') != tg_user:
            req.telegram_channel = tg_user
            req.save(update_fields=['telegram_channel', 'updated_at'])
        tg_url = f'https://t.me/{tg_user}' if tg_user else ''
        origin = ''
        api_base = ''
        store_api = ''
        if is_online and website:
            base = website.rstrip('/')
            if not base.startswith('http'):
                base = f'https://{base}'
            origin = base[:500]
            api_base = f'{base}/wp-json/wp/v2/product'[:500]
            store_api = f'{base}/wp-json/wc/store/v1/products'[:500]

        already = bool(
            req.status == PartnershipRequest.STATUS_ACTIVATED and req.created_store_id
        )
        store = req.created_store
        created_new = False

        if store is None:
            natural = Store.objects.filter(
                id__iexact=(req.store_name or '').strip()
            ).first()
            if not natural:
                natural_id = dj_slugify(req.store_name or '', allow_unicode=False)[:48]
                if natural_id:
                    natural = Store.objects.filter(id=natural_id).first()
            if natural:
                store = natural
            else:
                slug = unique_store_slug(req.store_name, website or tg_url)
                store = Store.objects.create(
                    id=slug,
                    name=req.store_name[:128],
                    name_fa=req.store_name[:128],
                    url=(website or tg_url)[:500],
                    telegram_url=tg_url[:500],
                    store_kind=target_kind,
                    delivery_days=req.delivery_days,
                    is_active=True,
                    crawler_enabled=is_online,
                    crawler_key=slug if is_online else '',
                    referral_param='ref',
                    referral_code='coremega',
                    origin_url=origin,
                    api_base_url=api_base,
                    store_api_url=store_api,
                )
                created_new = True

        store.name = (req.store_name or store.name)[:128]
        store.name_fa = (req.store_name or store.name_fa or store.name)[:128]
        if website:
            store.url = website[:500]
        elif tg_url and not (store.url or '').strip():
            store.url = tg_url[:500]
        if tg_url:
            store.telegram_url = tg_url[:500]
        store.store_kind = target_kind
        store.is_active = True
        if req.delivery_days:
            store.delivery_days = req.delivery_days
        postal = (req.postal_address or '').strip()
        if postal:
            store.address = postal[:2000]
        if is_online:
            if created_new:
                store.crawler_enabled = True
            if not store.crawler_key:
                store.crawler_key = store.id
            if origin and not store.origin_url:
                store.origin_url = origin
            if api_base and not store.api_base_url:
                store.api_base_url = api_base
            if store_api and not store.store_api_url:
                store.store_api_url = store_api
        else:
            store.crawler_enabled = False
            store.crawler_key = ''
            store.api_base_url = ''
            store.store_api_url = ''
        store.save()

        if not is_online and tg_user:
            StoreAdminSerializer()._sync_telegram_channel(store, tg_user, enabled=True)

        req.created_store = store
        req.status = PartnershipRequest.STATUS_ACTIVATED
        req.save(update_fields=['created_store', 'status', 'updated_at'])

        kind_label = 'آنلاین' if is_online else 'حضوری'
        if already and not created_new:
            msg = (
                f'فروشگاه «{store.name_fa or store.name}» با موفقیت فعال است و '
                f'با لیبل {kind_label} در فروشگاه‌های فعال ثبت شد.'
            )
        elif is_online:
            msg = (
                f'فروشگاه «{store.name_fa or store.name}» با موفقیت فعال شد و '
                'در فروشگاه‌های فعال (آنلاین) ثبت گردید.'
            )
        elif tg_user:
            msg = (
                f'فروشگاه «{store.name_fa or store.name}» با موفقیت فعال شد و '
                f'کانال تلگرام @{tg_user} برای کراول حضوری ثبت گردید.'
            )
        else:
            msg = (
                f'فروشگاه «{store.name_fa or store.name}» با موفقیت فعال شد و '
                'در فروشگاه‌های فعال با لیبل حضوری ثبت گردید. '
                'کراول خاموش است؛ موجودی از پنل فروشنده به‌روز می‌شود.'
            )

        return Response(
            {
                'ok': True,
                'id': req.id,
                'status': req.status,
                'already_active': already,
                'store_id': store.id,
                'store_kind': store.store_kind,
                'store': StoreAdminSerializer(store).data,
                'message': msg,
                'detail': msg,
            }
        )


class SponsorAdAdminSerializer(serializers.ModelSerializer):
    store_name = serializers.CharField(source='store.name', read_only=True)
    store_name_fa = serializers.CharField(source='store.name_fa', read_only=True)
    ends_on = serializers.SerializerMethodField()

    class Meta:
        model = SponsorAd
        fields = (
            'id',
            'store',
            'store_name',
            'store_name_fa',
            'banner',
            'title',
            'title_fa',
            'link_url',
            'label',
            'contract_date',
            'duration_days',
            'expires_at',
            'ends_on',
            'is_active',
            'sort_order',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'created_at',
            'updated_at',
            'ends_on',
            'store_name',
            'store_name_fa',
        )
        extra_kwargs = {
            'title': {'required': False, 'allow_blank': True},
            'title_fa': {'required': False, 'allow_blank': True},
            'link_url': {'required': False, 'allow_blank': True},
            'label': {'required': False, 'allow_blank': True},
            'banner': {'required': True},
            'expires_at': {'required': False, 'allow_null': True},
        }

    def get_ends_on(self, obj):
        end = obj.ends_on
        return end.isoformat() if end else None

    def create(self, validated_data):
        store = validated_data.get('store')
        if store and not validated_data.get('title'):
            validated_data['title'] = store.name
        if store and not validated_data.get('title_fa'):
            validated_data['title_fa'] = store.name_fa
        return super().create(validated_data)

    def update(self, instance, validated_data):
        validated_data.pop('id', None)
        return super().update(instance, validated_data)


class SponsorAdAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = SponsorAdAdminSerializer
    pagination_class = AdminPagination
    queryset = SponsorAd.objects.select_related('store').all().order_by('sort_order', 'id')
    lookup_field = 'id'

    @action(detail=True, methods=['post'])
    def toggle_active(self, request, id=None):
        ad = self.get_object()
        ad.is_active = not ad.is_active
        ad.save(update_fields=['is_active', 'updated_at'])
        return Response(self.get_serializer(ad).data)


class PartnerAdRequestAdminViewSet(viewsets.ViewSet):
    """Staff review of seller homepage banner requests."""

    permission_classes = [IsStaffUser]

    def list(self, request):
        status_filter = (request.query_params.get('status') or '').strip()
        qs = PartnerAdRequest.objects.select_related('store', 'sponsor_ad').all()
        if status_filter:
            qs = qs.filter(status=status_filter)
        page = self.paginate(qs, request)
        return Response(
            {
                'count': qs.count(),
                'results': [serialize_partner_ad_request(r) for r in page],
            }
        )

    def paginate(self, qs, request):
        try:
            page = max(1, int(request.query_params.get('page') or 1))
        except (TypeError, ValueError):
            page = 1
        try:
            page_size = min(100, max(1, int(request.query_params.get('page_size') or 20)))
        except (TypeError, ValueError):
            page_size = 20
        start = (page - 1) * page_size
        return list(qs[start : start + page_size])

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        req = PartnerAdRequest.objects.select_related('store').filter(pk=pk).first()
        if not req:
            return Response({'detail': 'یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)
        try:
            approve_partner_ad_request(req, reviewer=request.user)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        req.refresh_from_db()
        return Response(serialize_partner_ad_request(req))

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        req = PartnerAdRequest.objects.select_related('store').filter(pk=pk).first()
        if not req:
            return Response({'detail': 'یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)
        note = request.data.get('admin_note') or request.data.get('note') or ''
        try:
            reject_partner_ad_request(req, reviewer=request.user, note=note)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        req.refresh_from_db()
        return Response(serialize_partner_ad_request(req))

    @action(detail=True, methods=['post'])
    def remove(self, request, pk=None):
        req = PartnerAdRequest.objects.select_related('store', 'sponsor_ad').filter(pk=pk).first()
        if not req:
            return Response({'detail': 'یافت نشد.'}, status=status.HTTP_404_NOT_FOUND)
        if req.status not in (
            PartnerAdRequest.STATUS_APPROVED,
            PartnerAdRequest.STATUS_EXPIRED,
        ):
            return Response(
                {'detail': 'فقط تبلیغ تاییدشده قابل حذف دستی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        remove_partner_ad_request(req, reviewer=request.user)
        req.refresh_from_db()
        return Response(serialize_partner_ad_request(req))


class SitePageAdminViewSet(viewsets.ModelViewSet):
    """Staff CRUD for editable public pages (about / transparency)."""

    permission_classes = [IsStaffUser]
    serializer_class = SitePageSerializer
    pagination_class = None
    queryset = SitePage.objects.all().order_by('key')
    lookup_field = 'key'
    http_method_names = ['get', 'put', 'patch', 'head', 'options']

    def get_object(self):
        from apps.common.about_default import ABOUT_BODY_HTML, ABOUT_TITLE

        key = self.kwargs.get('key')
        obj = SitePage.objects.filter(key=key).first()
        if obj:
            return obj
        if key == 'about':
            return SitePage.objects.create(
                key='about',
                title=ABOUT_TITLE,
                body_html=ABOUT_BODY_HTML,
            )
        return super().get_object()


class TrustedSiteAdminViewSet(viewsets.ModelViewSet):
    """Staff CRUD for trusted news/blog sources."""

    permission_classes = [IsStaffUser]
    serializer_class = TrustedSiteSerializer
    pagination_class = AdminPagination
    queryset = TrustedSite.objects.all().order_by('sort_order', 'id')
    lookup_field = 'id'

    def create(self, request, *args, **kwargs):
        ensure_default_trusted_sites()
        return super().create(request, *args, **kwargs)


class TelegramChannelAdminViewSet(viewsets.ModelViewSet):
    """Staff CRUD for Telegram shop channels crawled into physical stores."""

    permission_classes = [IsStaffUser]
    serializer_class = TelegramCrawlChannelSerializer
    pagination_class = AdminPagination
    queryset = TelegramCrawlChannel.objects.select_related('store').all()

    def get_permissions(self):
        # Bot uses CRAWL_TRIGGER_TOKEN for list + sync (no staff session).
        if getattr(self, 'action', None) in ('sync_one', 'sync_all', 'list', 'retrieve'):
            return [IsStaffOrCrawlTrigger()]
        return super().get_permissions()

    def get_queryset(self):
        qs = super().get_queryset().order_by('sort_order', 'username')
        enabled = self.request.query_params.get('enabled')
        if enabled in ('1', 'true', 'True'):
            qs = qs.filter(enabled=True)
        elif enabled in ('0', 'false', 'False'):
            qs = qs.filter(enabled=False)
        return qs

    def list(self, request, *args, **kwargs):
        ensure_default_telegram_channels()
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        channel = serializer.save()
        ensure_store_for_channel(channel)

    def perform_update(self, serializer):
        channel = serializer.save()
        ensure_store_for_channel(channel)

    @action(detail=True, methods=['post'], url_path='sync')
    def sync_one(self, request, pk=None):
        channel = self.get_object()
        result = crawl_channel(channel, max_pages=int(
            request.data.get('max_pages') or request.data.get('maxPages') or 3
        ))
        return Response(result)

    @action(detail=False, methods=['post'], url_path='sync-all')
    def sync_all(self, request):
        result = crawl_all_channels(
            max_pages=int(
                request.data.get('max_pages') or request.data.get('maxPages') or 3
            ),
            only_enabled=True,
        )
        return Response(result)


def admin_blog_posts_filtered(qs, raw: str):
    """Staff search: title/slug/game/body, including 'gta 6' → gta-6."""
    q = (raw or '').strip()
    if not q:
        return qs
    folded = ' '.join(q.split())
    variants = {folded, folded.replace(' ', '-').replace('_', '-')}
    compact = folded.replace(' ', '').replace('-', '')
    if len(compact) >= 3:
        variants.add(compact)
    filt = Q()
    for token in variants:
        filt |= (
            Q(title_fa__icontains=token)
            | Q(title__icontains=token)
            | Q(slug__icontains=token)
            | Q(related_game_id__icontains=token)
            | Q(excerpt_fa__icontains=token)
            | Q(body_fa__icontains=token)
            | Q(source_url__icontains=token)
        )
    return qs.filter(filt)


class BlogPostAdminViewSet(viewsets.ModelViewSet):
    """Staff list/edit/create blog posts (crawl results + originals)."""

    permission_classes = [IsStaffUser]
    serializer_class = BlogPostAdminSerializer
    pagination_class = AdminPagination
    queryset = BlogPost.objects.select_related('trusted_site').all()
    lookup_field = 'slug'
    lookup_value_regex = r'[^/]+'
    http_method_names = ['get', 'post', 'patch', 'put', 'delete', 'head', 'options']

    def get_queryset(self):
        qs = super().get_queryset().order_by('-published_at', '-crawled_at')
        raw = (
            self.request.query_params.get('has_voice')
            or self.request.query_params.get('hasVoice')
        )
        if str(raw or '').strip().lower() in {'1', 'true', 'yes'}:
            qs = qs.exclude(voice_url='')
        return admin_blog_posts_filtered(qs, self.request.query_params.get('q') or '')

    def perform_create(self, serializer):
        serializer.save(admin_edited=True)

    def perform_update(self, serializer):
        serializer.save(admin_edited=True)


class CrawlBlogView(views.APIView):
    """Staff: crawl trusted sites → translate → publish (async by default)."""

    permission_classes = [IsStaffUser]
    _lock = __import__('threading').Lock()
    _running = False

    def post(self, request):
        import threading

        ensure_default_trusted_sites()
        site_id = request.data.get('site') or request.data.get('siteId')
        try:
            per_site = max(1, min(5, int(request.data.get('perSite') or request.data.get('per_site') or 1)))
        except (TypeError, ValueError):
            per_site = 1
        async_mode = request.data.get('async')
        if async_mode is None:
            async_mode = True

        if not async_mode:
            logs: list[str] = []

            def log(msg: str):
                logs.append(str(msg))

            summary = crawl_trusted_sites(site_id=site_id or None, per_site=per_site, log=log)
            return Response({**summary, 'logs': logs[-80:], 'status': 'completed'})

        with CrawlBlogView._lock:
            if CrawlBlogView._running:
                return Response(
                    {'detail': 'کراول بلاگ قبلی هنوز در حال اجراست.', 'status': 'busy'},
                    status=status.HTTP_409_CONFLICT,
                )
            CrawlBlogView._running = True

        def worker():
            try:
                summary = crawl_trusted_sites(
                    site_id=site_id or None,
                    per_site=per_site,
                    log=lambda m: print(m, flush=True),
                )
                print(f'Blog crawl finished: {summary}', flush=True)
            except Exception as e:
                print(f'Blog crawl failed: {e}', flush=True)
            finally:
                with CrawlBlogView._lock:
                    CrawlBlogView._running = False

        threading.Thread(target=worker, daemon=True).start()
        return Response(
            {
                'status': 'started',
                'detail': 'کراول بلاگ در پس‌زمینه شروع شد.',
                'per_site': per_site,
            },
            status=status.HTTP_202_ACCEPTED,
        )


class ReformatBlogView(views.APIView):
    """Staff: clean titles + ZoomG-style body for existing posts."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        try:
            limit = max(1, min(500, int(request.data.get('limit') or 200)))
        except (TypeError, ValueError):
            limit = 200
        retranslate = bool(request.data.get('retranslate'))
        persist_covers = request.data.get('persistCovers')
        if persist_covers is None:
            persist_covers = True
        else:
            persist_covers = bool(persist_covers)
        logs: list[str] = []
        summary = reformat_existing_posts(
            limit=limit,
            retranslate=retranslate,
            persist_covers=persist_covers,
            log=lambda m: logs.append(str(m)),
        )
        return Response({**summary, 'logs': logs[-100:], 'status': 'completed'})


class BlogWriterDraftView(views.APIView):
    """Staff: draft a Coremega-original article via Liara chat API."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        from apps.common.blog_game_match import CatalogHit, match_catalog_game_from_parts
        from apps.common.blog_voice import is_llm_voice_configured
        from apps.common.services_blog_writer import draft_original_article

        if not is_llm_voice_configured():
            return Response(
                {
                    'ok': False,
                    'detail': 'BLOG_VOICE_API_KEY روی سرور تنظیم نشده است.',
                },
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        topic = (
            request.data.get('topic')
            or request.data.get('title')
            or ''
        ).strip()
        news = (
            request.data.get('newsContext')
            or request.data.get('news_context')
            or ''
        ).strip()
        game_id = (
            request.data.get('gameId') or request.data.get('game_id') or ''
        ).strip()

        if not topic and not news:
            return Response(
                {'ok': False, 'detail': 'topic یا newsContext لازم است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        hit = None
        if game_id:
            try:
                from apps.catalog.models import Game

                g = Game.objects.filter(id=game_id).only('id', 'title', 'title_fa').first()
                if g:
                    hit = CatalogHit(
                        game_id=g.id,
                        title=g.title_fa or g.title or g.id,
                        needle=g.id,
                    )
            except Exception:
                hit = CatalogHit(game_id=game_id, title=game_id, needle=game_id)
        if hit is None:
            hit = match_catalog_game_from_parts(topic, news)

        result = draft_original_article(
            topic=topic or (hit.title if hit else 'خبر بازی'),
            news_context=news,
            hit=hit,
        )
        if not result.get('ok'):
            return Response(
                {
                    'ok': False,
                    'detail': result.get('error') or 'پیش‌نویس ناموفق بود',
                    **{k: result.get(k) for k in ('title_fa', 'body_fa', 'raw')},
                },
                status=status.HTTP_502_BAD_GATEWAY,
            )
        return Response(
            {
                'ok': True,
                'titleFa': result.get('title_fa') or '',
                'bodyFa': result.get('body_fa') or '',
                'gameId': hit.game_id if hit else '',
                'gameTitle': hit.title if hit else '',
            }
        )


class BlogWriterPublishView(views.APIView):
    """Staff: publish a drafted Coremega-original blog post."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        from apps.common.services_blog_writer import publish_original_post

        title_fa = (
            request.data.get('titleFa') or request.data.get('title_fa') or ''
        ).strip()
        body_fa = (
            request.data.get('bodyFa') or request.data.get('body_fa') or ''
        ).strip()
        excerpt_fa = (
            request.data.get('excerptFa') or request.data.get('excerpt_fa') or ''
        ).strip()
        game_id = (
            request.data.get('gameId') or request.data.get('game_id') or ''
        ).strip()
        cover = (
            request.data.get('coverImage') or request.data.get('cover_image') or ''
        ).strip()
        voice = (
            request.data.get('voiceUrl') or request.data.get('voice_url') or ''
        ).strip()
        slug = (request.data.get('slug') or '').strip()
        is_published = request.data.get('isPublished')
        if is_published is None:
            is_published = request.data.get('is_published')
        if is_published is None:
            is_published = True

        result = publish_original_post(
            title_fa=title_fa,
            body_fa=body_fa,
            excerpt_fa=excerpt_fa,
            game_id=game_id,
            cover_image=cover,
            voice_url=voice,
            slug=slug,
            is_published=bool(is_published),
        )
        if not result.get('ok'):
            return Response(
                {'ok': False, 'detail': result.get('error') or 'انتشار ناموفق'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({'ok': True, 'post': result['post']}, status=status.HTTP_201_CREATED)


class RepairBlogCoversView(views.APIView):
    """Staff: replace dead /media blog covers with remote og:image URLs."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        try:
            limit = max(1, min(500, int(request.data.get('limit') or 200)))
        except (TypeError, ValueError):
            limit = 200
        logs: list[str] = []
        summary = repair_blog_covers(
            limit=limit,
            log=lambda m: logs.append(str(m)),
        )
        return Response({**summary, 'logs': logs[-100:], 'status': 'completed'})


class RepairGameCoversView(views.APIView):
    """Staff: fix empty/dead game covers → inherit / static / optional Steam CDN."""

    permission_classes = [IsStaffUser]

    def post(self, request):
        from apps.catalog.services_covers import sanitize_game_covers

        try:
            limit = max(1, min(1000, int(request.data.get('limit') or 500)))
        except (TypeError, ValueError):
            limit = 500
        force = bool(request.data.get('force'))
        remote = request.data.get('remote')
        if remote is None:
            remote = True
        else:
            remote = bool(remote)
        try:
            remote_limit = max(
                0, min(200, int(request.data.get('remoteLimit') or request.data.get('remote_limit') or 25))
            )
        except (TypeError, ValueError):
            remote_limit = 25
        sanitize = bool(
            request.data.get('sanitize')
            or request.data.get('clearPromo')
            or request.data.get('clear_promo')
        )
        logs: list[str] = []
        sanitize_summary = None
        if sanitize:
            sanitize_summary = sanitize_game_covers(
                log=lambda m: logs.append(str(m)),
            )
        summary = repair_game_covers(
            limit=limit,
            force=force,
            remote=remote,
            remote_limit=remote_limit,
            log=lambda m: logs.append(str(m)),
        )
        payload = {**summary, 'logs': logs[-120:], 'status': 'completed'}
        if sanitize_summary is not None:
            payload['sanitize'] = sanitize_summary
        return Response(payload)


class ReviewAdminViewSet(viewsets.ModelViewSet):
    permission_classes = [IsStaffUser]
    serializer_class = ReviewAdminSerializer
    pagination_class = AdminPagination
    queryset = (
        StoreReview.objects.select_related('store', 'game', 'parent', 'user')
        .annotate(reply_count=Count('replies'))
        .all()
    )

    def get_queryset(self):
        qs = super().get_queryset()
        store_id = self.request.query_params.get('store')
        game_id = self.request.query_params.get('game')
        kind = (self.request.query_params.get('kind') or '').strip().lower()
        if store_id:
            qs = qs.filter(store_id=store_id)
        if game_id:
            qs = qs.filter(game_id=game_id)
        if kind in ('root', 'top', 'comments'):
            qs = qs.filter(parent__isnull=True)
        elif kind in ('reply', 'replies'):
            qs = qs.filter(parent__isnull=False)
        q = (self.request.query_params.get('q') or '').strip()
        if q:
            qs = qs.filter(
                Q(author__icontains=q)
                | Q(text__icontains=q)
                | Q(game_id__icontains=q)
                | Q(game__title__icontains=q)
                | Q(user__username__icontains=q)
            )
        return qs


class ReviewVoteAdminSerializer(serializers.ModelSerializer):
    review_author = serializers.CharField(source='review.author', read_only=True)
    review_text = serializers.SerializerMethodField()
    username = serializers.SerializerMethodField()
    vote_label = serializers.SerializerMethodField()

    class Meta:
        model = ReviewVote
        fields = (
            'id',
            'review_id',
            'review_author',
            'review_text',
            'vote',
            'vote_label',
            'visitor_key',
            'user_id',
            'username',
            'created_at',
            'updated_at',
        )
        read_only_fields = fields

    def get_username(self, obj):
        return obj.user.username if obj.user_id else ''

    def get_review_text(self, obj):
        text = (obj.review.text or '') if obj.review_id else ''
        return text[:120]

    def get_vote_label(self, obj):
        return 'like' if obj.vote == ReviewVote.VOTE_LIKE else 'dislike'


class ReviewVoteAdminViewSet(
    mixins.DestroyModelMixin, viewsets.ReadOnlyModelViewSet
):
    """Staff: inspect / delete review like-dislike votes."""

    permission_classes = [IsStaffUser]
    serializer_class = ReviewVoteAdminSerializer
    pagination_class = AdminPagination
    http_method_names = ['get', 'delete', 'head', 'options']
    queryset = ReviewVote.objects.select_related('review', 'user').all()

    def get_queryset(self):
        qs = super().get_queryset()
        review_id = self.request.query_params.get('review')
        vote = (self.request.query_params.get('vote') or '').strip().lower()
        if review_id:
            qs = qs.filter(review_id=review_id)
        if vote in ('like', '1', '+1'):
            qs = qs.filter(vote=ReviewVote.VOTE_LIKE)
        elif vote in ('dislike', '-1'):
            qs = qs.filter(vote=ReviewVote.VOTE_DISLIKE)
        return qs.order_by('-created_at')

    def destroy(self, request, *args, **kwargs):
        vote = self.get_object()
        review = vote.review
        with transaction.atomic():
            if vote.vote == ReviewVote.VOTE_LIKE:
                StoreReview.objects.filter(pk=review.pk, likes_count__gt=0).update(
                    likes_count=F('likes_count') - 1
                )
            else:
                StoreReview.objects.filter(pk=review.pk, dislikes_count__gt=0).update(
                    dislikes_count=F('dislikes_count') - 1
                )
            vote.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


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
    avatar = serializers.SerializerMethodField()
    referral_code = serializers.SerializerMethodField()
    referred_by_id = serializers.SerializerMethodField()
    referred_by_username = serializers.SerializerMethodField()
    successful_invites = serializers.SerializerMethodField()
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
            'avatar',
            'referral_code',
            'referred_by_id',
            'referred_by_username',
            'successful_invites',
            'is_staff',
            'is_active',
            'date_joined',
            'last_login',
        )
        read_only_fields = fields

    def _profile(self, obj):
        try:
            return obj.profile
        except Profile.DoesNotExist:
            return None

    def get_phone(self, obj):
        profile = self._profile(obj)
        return profile.phone if profile else ''

    def get_avatar(self, obj):
        profile = self._profile(obj)
        if not profile:
            return ''
        profile.ensure_defaults()
        return profile.avatar or ''

    def get_referral_code(self, obj):
        profile = self._profile(obj)
        if not profile:
            return ''
        profile.ensure_defaults()
        return profile.referral_code or ''

    def get_referred_by_id(self, obj):
        profile = self._profile(obj)
        return profile.referred_by_id if profile else None

    def get_referred_by_username(self, obj):
        profile = self._profile(obj)
        if not profile or not profile.referred_by_id:
            return ''
        return profile.referred_by.username

    def get_successful_invites(self, obj):
        cached = getattr(obj, 'successful_invites', None)
        if cached is not None:
            return cached
        return Profile.objects.filter(referred_by=obj).count()


class UserAdminViewSet(viewsets.ReadOnlyModelViewSet):
    """Registered end-users (staff can mint/refresh token via action only)."""

    permission_classes = [IsStaffUser]
    serializer_class = UserAdminSerializer
    pagination_class = AdminPagination
    http_method_names = ['get', 'post', 'head', 'options']

    def get_queryset(self):
        qs = (
            User.objects.select_related('profile', 'profile__referred_by')
            .annotate(successful_invites=Count('referrals'))
            .order_by('-date_joined')
        )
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
                | Q(profile__referral_code__icontains=q)
            )
        return qs.distinct()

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

    @action(detail=True, methods=['post'], url_path='set-password')
    def set_password(self, request, pk=None):
        password = (request.data.get('password') or '').strip()
        if len(password) < 6:
            return Response(
                {'detail': 'رمز باید حداقل ۶ کاراکتر باشد.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = self.get_object()
        user.set_password(password)
        user.save()
        Token.objects.filter(user=user).delete()
        return Response(
            {
                'id': user.id,
                'username': user.username,
                'message': f'رمز کاربر «{user.username}» به‌روز شد.',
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

        qs = qs.prefetch_related(
            Prefetch(
                'offers',
                queryset=Offer.objects.filter(in_stock=True).only(
                    'id', 'game_id', 'capacity_id', 'store_id', 'in_stock'
                ),
            )
        )

        paginator = AdminPagination()
        page = paginator.paginate_queryset(qs, request, view=self)
        games = page if page is not None else qs

        rows = []
        for g in games:
            stock_offers = list(g.offers.all())
            caps = sorted(
                {o.capacity_id for o in stock_offers if o.capacity_id is not None}
            )
            stores = sorted(
                {o.store_id for o in stock_offers if o.store_id}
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
