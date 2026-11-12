"""Public outbound click tracking + partner conversion postback."""
from __future__ import annotations

import hmac
import uuid
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from django.conf import settings
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import permissions, status, views
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.catalog.models import Game
from apps.common.site_analytics import client_ip, is_internal_ip, normalize_visitor_key
from apps.marketplace.models import Capacity, OutboundClick, SponsorAd, Store

ALLOWED_SOURCES = {
    OutboundClick.SOURCE_DIRECT,
    OutboundClick.SOURCE_SPONSOR_HOME,
}

ALLOWED_EVENTS = {
    OutboundClick.EVENT_PURCHASE,
    OutboundClick.EVENT_DOWNLOAD,
    OutboundClick.EVENT_OTHER,
}


def _user_attribution(user):
    """MVP snapshot of username + phone for admin click list."""
    if not user or not getattr(user, 'is_authenticated', False):
        return None, '', ''
    username = (user.username or '').strip()
    phone = ''
    try:
        phone = (user.profile.phone or '').strip()
    except Exception:
        phone = ''
    return user, username, phone


def enrich_destination_url(
    url: str,
    token: uuid.UUID | str,
    *,
    referral_param: str = '',
    referral_code: str = '',
) -> str:
    """Attach cm_click + store referral query so shop can attribute the sale."""
    raw = (url or '').strip()
    if not raw:
        return raw
    param = (referral_param or '').strip() or 'ref'
    code = (referral_code or '').strip()
    try:
        parts = urlsplit(raw)
        q = dict(parse_qsl(parts.query, keep_blank_values=True))
        # Do not overwrite a code the offer URL already carries.
        if code and param and not q.get(param):
            q[param] = code
        q['cm_click'] = str(token)
        return urlunsplit(
            (parts.scheme, parts.netloc, parts.path, urlencode(q), parts.fragment)
        )[:1000]
    except Exception:
        bits = [f'cm_click={token}']
        if code:
            bits.insert(0, f'{param}={code}')
        sep = '&' if '?' in raw else '?'
        return f'{raw}{sep}{"&".join(bits)}'[:1000]


def public_go_url(token: uuid.UUID | str) -> str:
    path = f'/go/{token}/'
    # Browsers in-region often cannot complete TLS to the Arvan API hostname.
    # Vercel already rewrites https://coremega.ir/go/... to the API.
    if getattr(settings, 'DEBUG', False):
        return path
    origin = (getattr(settings, 'PUBLIC_SITE_ORIGIN', '') or 'https://coremega.ir').rstrip('/')
    return f'{origin}{path}'


class OutboundClickCreateView(views.APIView):
    """Create a pending outbound intent; counting happens on GET /go/<token>/.

    Guests are allowed (attributed=False). Logged-in users still get username/phone
    snapshots when the session cookie is present.
    """

    permission_classes = [permissions.AllowAny]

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
        source = (
            request.data.get('source')
            or OutboundClick.SOURCE_DIRECT
        )
        source = str(source).strip() or OutboundClick.SOURCE_DIRECT
        if source not in ALLOWED_SOURCES:
            source = OutboundClick.SOURCE_DIRECT

        sponsor_ad_id = (
            request.data.get('sponsorAdId')
            or request.data.get('sponsor_ad_id')
            or request.data.get('sponsorAd')
            or ''
        )
        sponsor_ad_id = str(sponsor_ad_id).strip()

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

        sponsor_ad = None
        if source == OutboundClick.SOURCE_SPONSOR_HOME and sponsor_ad_id:
            sponsor_ad = SponsorAd.objects.filter(id=sponsor_ad_id).first()

        user, username, phone = _user_attribution(request.user)
        visitor_key = normalize_visitor_key(
            request.data.get('visitorKey') or request.data.get('visitor_key') or ''
        )
        marked_internal = bool(
            request.data.get('internal') or request.data.get('isInternal')
        )
        token = uuid.uuid4()
        live = bool(getattr(store, 'affiliate_is_live', lambda: False)())
        destination = enrich_destination_url(
            url,
            token,
            referral_param=(store.referral_param or '') if live else '',
            referral_code=(store.referral_code or '') if live else '',
        )

        click = OutboundClick.objects.create(
            store=store,
            game=game,
            capacity=capacity,
            user=user,
            username=username,
            phone=phone,
            source=source,
            sponsor_ad=sponsor_ad,
            token=token,
            status=OutboundClick.STATUS_PENDING,
            url=destination,
            visitor_key=visitor_key,
            is_internal=marked_internal or is_internal_ip(client_ip(request)),
        )
        go_url = public_go_url(click.token)
        return Response(
            {
                'id': click.id,
                'token': str(click.token),
                'goUrl': go_url,
                'destinationUrl': click.url,
                'ok': True,
                'attributed': bool(user),
                'source': click.source,
                'status': click.status,
            },
            status=status.HTTP_201_CREATED,
        )


class OutboundGoRedirectView(views.APIView):
    """Mark click as landed (counts as store entry) and redirect to destination."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]

    def get(self, request, token):
        click = get_object_or_404(OutboundClick, token=token)
        now = timezone.now()
        update_fields = []
        if click.status == OutboundClick.STATUS_PENDING:
            click.status = OutboundClick.STATUS_LANDED
            click.landed_at = now
            update_fields.extend(['status', 'landed_at'])
        elif click.status == OutboundClick.STATUS_LANDED and not click.landed_at:
            click.landed_at = now
            update_fields.append('landed_at')
        # converted stays converted; still redirect
        if update_fields:
            click.save(update_fields=update_fields)
        return HttpResponseRedirect(click.url)


class OutboundConversionView(views.APIView):
    """Partner postback: mark a landed click as converted (purchase/download)."""

    authentication_classes = []
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'postback'

    def post(self, request):
        token_raw = (
            request.data.get('token')
            or request.data.get('clickId')
            or request.data.get('click_id')
            or request.data.get('cm_click')
            or ''
        )
        token_raw = str(token_raw).strip()
        event = (
            request.data.get('event')
            or request.data.get('conversionEvent')
            or request.data.get('conversion_event')
            or OutboundClick.EVENT_OTHER
        )
        event = str(event).strip().lower()
        if event not in ALLOWED_EVENTS:
            event = OutboundClick.EVENT_OTHER
        external_ref = (
            request.data.get('externalRef')
            or request.data.get('external_ref')
            or request.data.get('orderId')
            or ''
        )
        external_ref = str(external_ref).strip()[:128]
        amount_raw = (
            request.data.get('amount')
            or request.data.get('conversionAmount')
            or request.data.get('conversion_amount')
        )
        conversion_amount = None
        if amount_raw is not None and str(amount_raw).strip() != '':
            try:
                conversion_amount = int(float(str(amount_raw).replace(',', '')))
                if conversion_amount <= 0:
                    conversion_amount = None
            except (TypeError, ValueError):
                conversion_amount = None
        secret = (
            request.data.get('secret')
            or request.data.get('postbackSecret')
            or request.headers.get('X-Postback-Secret')
            or ''
        )
        secret = str(secret).strip()

        if not token_raw:
            return Response(
                {'detail': 'token or clickId is required'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        click = None
        try:
            click = OutboundClick.objects.select_related('store').get(token=token_raw)
        except (OutboundClick.DoesNotExist, ValueError, TypeError):
            # allow numeric id fallback for partners
            try:
                click = OutboundClick.objects.select_related('store').get(pk=int(token_raw))
            except (OutboundClick.DoesNotExist, ValueError, TypeError):
                click = None
        if not click:
            return Response({'detail': 'click not found'}, status=status.HTTP_404_NOT_FOUND)

        expected = (click.store.postback_secret or '').strip()
        if not expected:
            return Response(
                {
                    'detail': 'postback secret is not configured for this store',
                    'code': 'postback_secret_required',
                },
                status=status.HTTP_403_FORBIDDEN,
            )
        ok = (
            len(secret) == len(expected)
            and hmac.compare_digest(secret.encode('utf-8'), expected.encode('utf-8'))
        )
        if not ok:
            return Response(
                {'detail': 'invalid postback secret'},
                status=status.HTTP_403_FORBIDDEN,
            )

        now = timezone.now()
        fields = ['status', 'converted_at', 'conversion_event']
        if click.status == OutboundClick.STATUS_PENDING:
            click.status = OutboundClick.STATUS_CONVERTED
            if not click.landed_at:
                click.landed_at = now
                fields.append('landed_at')
        else:
            click.status = OutboundClick.STATUS_CONVERTED
        click.converted_at = now
        click.conversion_event = event
        if external_ref:
            click.external_ref = external_ref
            fields.append('external_ref')
        if conversion_amount is not None:
            click.conversion_amount = conversion_amount
            fields.append('conversion_amount')
        click.save(update_fields=fields)
        return Response(
            {
                'ok': True,
                'id': click.id,
                'token': str(click.token),
                'status': click.status,
                'conversionEvent': click.conversion_event,
                'conversionAmount': click.conversion_amount,
            }
        )
