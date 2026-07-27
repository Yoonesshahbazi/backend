"""Partner-facing API (store-scoped)."""
from __future__ import annotations

import os
import re

from django.contrib.auth import authenticate, get_user_model
from rest_framework import permissions, status, views
from rest_framework.authtoken.models import Token
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.common.media_service import save_upload
from apps.marketplace.models import (
    Offer,
    PartnerAdRequest,
    PartnerCatalogImport,
    StoreGame,
    StorePartnerAccess,
)
from apps.marketplace.services_sponsor import serialize_partner_ad_request
from apps.marketplace.telegram_crawl.sync import normalize_username
from apps.partner.excel import parse_catalog_workbook
from apps.partner.permissions import IsStorePartner
from apps.partner.services import (
    create_partner_game_with_offers,
    require_activated_partnership,
    store_dashboard_stats,
)

User = get_user_model()

# Web creatives: 8MB default (was 150MB). Override with PARTNER_BANNER_MAX_BYTES.
PARTNER_BANNER_MAX_BYTES = int(
    os.environ.get('PARTNER_BANNER_MAX_BYTES', str(8 * 1024 * 1024))
)
DURATION_CHOICES = {c[0] for c in PartnerAdRequest.DURATION_CHOICES}


def normalize_banner_link(raw: str) -> str:
    """Required destination behind a partner banner: website or Telegram channel."""
    s = (raw or '').strip()
    if not s:
        raise ValueError('لینک پشت بنر الزامی است (سایت یا کانال تلگرام).')

    low = s.lower()
    if s.startswith('@') or 't.me/' in low or 'telegram.me/' in low:
        user = normalize_username(s)
        if not user or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{3,31}', user):
            raise ValueError('آیدی کانال تلگرام معتبر نیست (مثلاً @coremega_game).')
        return f'https://t.me/{user}'

    if not re.match(r'^https?://', s, re.I):
        s = f'https://{s}'
    host = re.sub(r'^https?://', '', s, flags=re.I).split('/')[0].split(':')[0]
    if '.' not in host:
        raise ValueError(
            'لینک پشت بنر معتبر نیست. آدرس سایت (مثل https://coremega.ir) '
            'یا کانال تلگرام (مثل https://t.me/coremega_game یا @coremega_game) وارد کنید.'
        )
    return s[:500]


class PartnerLoginView(views.APIView):
    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def post(self, request):
        from apps.common.auth_cookies import SCOPE_PARTNER, set_auth_cookie

        username = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        if not username or not password:
            return Response(
                {'detail': 'نام کاربری و رمز عبور الزامی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user = authenticate(
            request, username=username, password=password
        ) or authenticate(
            request, username=username.lower(), password=password
        )
        if not user:
            return Response(
                {'detail': 'نام کاربری یا رمز عبور نادرست است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        access = (
            StorePartnerAccess.objects.select_related('store')
            .filter(user=user, is_active=True)
            .first()
        )
        if not access:
            return Response(
                {'detail': 'این حساب دسترسی پنل فروشگاه ندارد.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        if user.is_staff:
            return Response(
                {'detail': 'حساب ادمین باید از پنل ادمین وارد شود.'},
                status=status.HTTP_403_FORBIDDEN,
            )
        token, _ = Token.objects.get_or_create(user=user)
        store = access.store
        resp = Response(
            {
                'ok': True,
                'auth': 'cookie',
                'username': user.username,
                'store': {
                    'id': store.id,
                    'name': store.name,
                    'name_fa': store.name_fa,
                    'logo': store.logo or '',
                    'store_kind': store.store_kind,
                    'is_active': store.is_active,
                },
            }
        )
        set_auth_cookie(resp, SCOPE_PARTNER, token.key)
        return resp


class PartnerLogoutView(views.APIView):
    permission_classes = [IsStorePartner]

    def post(self, request):
        from apps.common.auth_cookies import SCOPE_PARTNER, clear_auth_cookie

        Token.objects.filter(user=request.user).delete()
        resp = Response({'detail': 'خروج انجام شد.'})
        clear_auth_cookie(resp, SCOPE_PARTNER)
        return resp


class PartnerMeView(views.APIView):
    permission_classes = [IsStorePartner]

    def get(self, request):
        store = request.partner_store
        return Response(
            {
                'username': request.user.username,
                'store': {
                    'id': store.id,
                    'name': store.name,
                    'name_fa': store.name_fa,
                    'logo': store.logo or '',
                    'url': store.url or '',
                    'telegram_url': store.telegram_url or '',
                    'instagram_url': store.instagram_url or '',
                    'entry_url': store.entry_url or '',
                    'store_kind': store.store_kind,
                    'is_active': store.is_active,
                },
                'logo_required': not bool((store.logo or '').strip()),
            }
        )


class PartnerDashboardView(views.APIView):
    permission_classes = [IsStorePartner]

    def get(self, request):
        return Response(store_dashboard_stats(request.partner_store))


def _normalize_http_url(raw: str) -> str:
    u = (raw or '').strip()
    if not u:
        return ''
    if not u.startswith(('http://', 'https://', 'tg://')):
        if u.startswith('t.me/') or u.startswith('telegram.me/'):
            u = f'https://{u}'
        elif u.startswith('@'):
            u = f'https://t.me/{u[1:]}'
        elif 'instagram.com' in u or 't.me' in u:
            u = f'https://{u.lstrip("/")}'
        else:
            u = f'https://{u}'
    return u[:500]


class PartnerStoreProfileView(views.APIView):
    """PATCH store entry / social links (scoped to partner store)."""

    permission_classes = [IsStorePartner]

    def patch(self, request):
        store = request.partner_store
        data = request.data or {}
        fields = []
        if 'telegramUrl' in data or 'telegram_url' in data:
            store.telegram_url = _normalize_http_url(
                data.get('telegramUrl') or data.get('telegram_url') or ''
            )
            fields.append('telegram_url')
        if 'instagramUrl' in data or 'instagram_url' in data:
            store.instagram_url = _normalize_http_url(
                data.get('instagramUrl') or data.get('instagram_url') or ''
            )
            fields.append('instagram_url')
        if 'url' in data:
            store.url = _normalize_http_url(data.get('url') or '')
            fields.append('url')
        if 'address' in data:
            store.address = str(data.get('address') or '').strip()[:2000]
            fields.append('address')
        # If physical and main url empty, prefer telegram then instagram as entry
        if store.store_kind == store.KIND_PHYSICAL and not (store.url or '').strip():
            fallback = (store.telegram_url or store.instagram_url or '').strip()
            if fallback:
                store.url = fallback
                if 'url' not in fields:
                    fields.append('url')
        if fields:
            store.save(update_fields=fields)
        return Response(store_dashboard_stats(store))


class PartnerLogoUploadView(views.APIView):
    permission_classes = [IsStorePartner]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get('file') or request.FILES.get('image')
        if not upload:
            return Response(
                {'detail': 'فایل تصویر ارسال نشده است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            result = save_upload(upload, folder='stores', request=request)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        url = result.get('url') or result.get('path') or ''
        store = request.partner_store
        store.logo = url
        store.save(update_fields=['logo'])
        return Response({'url': url, 'logo': url, 'store_id': store.id})


class PartnerMediaUploadView(views.APIView):
    """Upload cover (or other allowed) images for partner game forms."""

    permission_classes = [IsStorePartner]
    parser_classes = [MultiPartParser, FormParser]
    ALLOWED_FOLDERS = frozenset({'covers', 'stores'})

    def post(self, request):
        upload = request.FILES.get('file') or request.FILES.get('image')
        if not upload:
            return Response(
                {'detail': 'فایل تصویر ارسال نشده است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        folder = (request.data.get('folder') or 'covers').strip().lower()
        if folder not in self.ALLOWED_FOLDERS:
            folder = 'covers'
        try:
            result = save_upload(upload, folder=folder, request=request)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


def _banner_max_mb() -> int:
    return max(1, round(PARTNER_BANNER_MAX_BYTES / (1024 * 1024)))


class PartnerBannerUploadView(views.APIView):
    """Homepage sponsor banner upload — sized via PARTNER_BANNER_MAX_BYTES."""

    permission_classes = [IsStorePartner]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        upload = request.FILES.get('file') or request.FILES.get('image')
        if not upload:
            return Response(
                {'detail': 'فایل تصویر ارسال نشده است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        size = getattr(upload, 'size', None) or 0
        if size > PARTNER_BANNER_MAX_BYTES:
            return Response(
                {'detail': f'حجم فایل حداکثر {_banner_max_mb()} مگابایت است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            result = save_upload(
                upload,
                folder='sponsors',
                request=request,
                max_bytes=PARTNER_BANNER_MAX_BYTES,
            )
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(result)


class PartnerAdRequestListCreateView(views.APIView):
    """Seller homepage banner advertisement requests."""

    permission_classes = [IsStorePartner]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request):
        qs = (
            PartnerAdRequest.objects.filter(store=request.partner_store)
            .select_related('store', 'sponsor_ad')
            .order_by('-created_at')[:100]
        )
        return Response(
            {
                'results': [serialize_partner_ad_request(r) for r in qs],
                'duration_choices': [
                    {'value': v, 'label': label, 'days': PartnerAdRequest.DURATION_DAYS[v]}
                    for v, label in PartnerAdRequest.DURATION_CHOICES
                ],
                'banner_hint': {
                    'aspect': '16:9',
                    'recommended': '1920×1080',
                    'max_mb': _banner_max_mb(),
                },
            }
        )

    def post(self, request):
        store = request.partner_store
        try:
            require_activated_partnership(store)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        title = (request.data.get('title') or '').strip()
        banner = (request.data.get('banner') or '').strip()
        link_raw = (request.data.get('link_url') or request.data.get('linkUrl') or '').strip()
        duration = (request.data.get('duration') or PartnerAdRequest.DURATION_1D).strip()

        if not title:
            return Response(
                {'detail': 'عنوان بنر الزامی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not banner:
            return Response(
                {'detail': 'تصویر بنر الزامی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            link_url = normalize_banner_link(link_raw)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        if duration not in DURATION_CHOICES:
            return Response(
                {'detail': 'مدت اعتبار انتشار نامعتبر است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        pending = PartnerAdRequest.objects.filter(
            store=store, status=PartnerAdRequest.STATUS_PENDING
        ).count()
        if pending >= 5:
            return Response(
                {
                    'detail': '۵ درخواست در انتظار تایید دارید. منتظر بررسی ادمین بمانید.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        req = PartnerAdRequest.objects.create(
            store=store,
            title=title[:128],
            banner=banner[:512],
            link_url=link_url,
            duration=duration,
            status=PartnerAdRequest.STATUS_PENDING,
            created_by=request.user,
        )
        return Response(
            {
                **serialize_partner_ad_request(req),
                'detail': 'درخواست ثبت شد و پس از تایید ادمین روی سایت منتشر می‌شود.',
            },
            status=status.HTTP_201_CREATED,
        )


class PartnerGamesView(views.APIView):
    permission_classes = [IsStorePartner]
    parser_classes = [JSONParser, FormParser, MultiPartParser]

    def get(self, request):
        store = request.partner_store
        sgs = (
            StoreGame.objects.filter(store=store, is_active=True)
            .select_related('game')
            .order_by('game__title')
        )
        offers = Offer.objects.filter(store=store).select_related('capacity')
        by_game: dict[str, list] = {}
        for o in offers:
            by_game.setdefault(o.game_id, []).append(
                {
                    'id': o.id,
                    'capacity': o.capacity_id,
                    'price': o.price,
                    'in_stock': o.in_stock,
                    'product_url': o.product_url or '',
                }
            )
        results = []
        for sg in sgs:
            g = sg.game
            results.append(
                {
                    'game_id': g.id,
                    'title': g.title,
                    'title_fa': g.title_fa,
                    'console': g.console,
                    'cover': g.cover or '',
                    'offers': by_game.get(g.id, []),
                    'store_id': store.id,
                    'store_name': store.name_fa or store.name,
                }
            )
        return Response(
            {
                'count': len(results),
                'store': {
                    'id': store.id,
                    'name': store.name,
                    'name_fa': store.name_fa,
                    'store_kind': store.store_kind,
                },
                'results': results,
            }
        )

    def post(self, request):
        """Register a game (+ capacities) linked to the partner's store."""
        try:
            payload = create_partner_game_with_offers(
                request.partner_store,
                request.data or {},
            )
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        return Response(payload, status=status.HTTP_201_CREATED)


class PartnerImportListCreateView(views.APIView):
    permission_classes = [IsStorePartner]
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    def get(self, request):
        qs = PartnerCatalogImport.objects.filter(
            store=request.partner_store
        ).order_by('-created_at')[:50]
        return Response(
            {
                'results': [
                    {
                        'id': i.id,
                        'file_name': i.file_name,
                        'status': i.status,
                        'row_count': len(i.rows or []),
                        'admin_note': i.admin_note,
                        'created_at': i.created_at.isoformat(),
                        'reviewed_at': (
                            i.reviewed_at.isoformat() if i.reviewed_at else None
                        ),
                    }
                    for i in qs
                ]
            }
        )

    def post(self, request):
        store = request.partner_store
        try:
            require_activated_partnership(store)
        except ValueError as e:
            return Response({'detail': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        if not (store.logo or '').strip():
            return Response(
                {
                    'detail': 'قبل از بارگذاری اکسل، لوگوی فروشگاه را آپلود کنید.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        upload = request.FILES.get('file') or request.FILES.get('excel')
        if not upload:
            return Response(
                {'detail': 'فایل اکسل (.xlsx) الزامی است.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        name = getattr(upload, 'name', '') or 'catalog.xlsx'
        if not str(name).lower().endswith(('.xlsx', '.xlsm')):
            return Response(
                {'detail': 'فقط فایل .xlsx پذیرفته می‌شود.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            rows = parse_catalog_workbook(upload.read())
        except Exception as e:
            return Response(
                {'detail': f'خطا در خواندن اکسل: {e}'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # One pending at a time
        pending = PartnerCatalogImport.objects.filter(
            store=store, status=PartnerCatalogImport.STATUS_PENDING
        ).count()
        if pending >= 3:
            return Response(
                {
                    'detail': '۳ ایمپورت در انتظار تایید دارید. منتظر بررسی ادمین بمانید.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        imp = PartnerCatalogImport.objects.create(
            store=store,
            uploaded_by=request.user,
            file_name=str(name)[:255],
            rows=rows,
            status=PartnerCatalogImport.STATUS_PENDING,
        )
        return Response(
            {
                'id': imp.id,
                'status': imp.status,
                'row_count': len(rows),
                'detail': 'اکسل ثبت شد و پس از تایید ادمین روی سایت منتشر می‌شود.',
            },
            status=status.HTTP_201_CREATED,
        )


class PartnerClicksSummaryView(views.APIView):
    """Partner: same click tracker rules as admin, locked to own store only."""

    permission_classes = [IsStorePartner]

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
            build_outbound_click_summary(
                days=days,
                limit=recent_limit,
                store=request.partner_store,
            )
        )
