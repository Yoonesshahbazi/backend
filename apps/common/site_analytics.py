"""First-party visit analytics: source, device, city, internal-IP exclusion."""

from __future__ import annotations

import hashlib
import ipaddress
import os
import re
from urllib.parse import parse_qs, urlencode, urlparse

from collections import defaultdict
from datetime import datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP

from django.conf import settings
from django.db.models import Count, Q
from django.db.models.functions import TruncDate
from django.utils import timezone

from apps.common.models import AnalyticsExcludedIp, SiteVisit

_BOT_UA = re.compile(
    r'(bot|crawl|spider|slurp|facebookexternalhit|preview|lighthouse|headless)',
    re.I,
)
_MOBILE_UA = re.compile(r'Mobile|Android|iPhone|webOS|Opera Mini', re.I)
_TABLET_UA = re.compile(r'iPad|Tablet|PlayBook', re.I)
_VISITOR_KEY_RE = re.compile(r'^[A-Za-z0-9._:-]{8,64}$')


def client_ip(request) -> str:
    forwarded = (request.META.get('HTTP_X_FORWARDED_FOR') or '').split(',')
    for part in forwarded:
        cand = part.strip()
        if _valid_ip(cand):
            return cand
    real = (request.META.get('HTTP_X_REAL_IP') or '').strip()
    if _valid_ip(real):
        return real
    remote = (request.META.get('REMOTE_ADDR') or '').strip()
    return remote if _valid_ip(remote) else ''


def _valid_ip(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
        return True
    except ValueError:
        return False


def is_private_ip(ip: str) -> bool:
    try:
        return ipaddress.ip_address(ip).is_private or ipaddress.ip_address(ip).is_loopback
    except ValueError:
        return False


def hash_ip(ip: str) -> str:
    if not ip:
        return ''
    raw = f'{settings.SECRET_KEY}:visit-ip:{ip}'
    return hashlib.sha256(raw.encode('utf-8')).hexdigest()[:40]


def env_internal_ips() -> set[str]:
    raw = os.environ.get('ANALYTICS_INTERNAL_IPS', '')
    return {p.strip() for p in raw.split(',') if _valid_ip(p.strip())}


def is_internal_ip(ip: str) -> bool:
    if not ip:
        return False
    if ip in env_internal_ips():
        return True
    return AnalyticsExcludedIp.objects.filter(ip=ip).exists()


def is_bot(user_agent: str) -> bool:
    return bool(_BOT_UA.search(user_agent or ''))


def device_from_ua(user_agent: str) -> str:
    ua = user_agent or ''
    if _TABLET_UA.search(ua):
        return SiteVisit.DEVICE_TABLET
    if _MOBILE_UA.search(ua):
        return SiteVisit.DEVICE_MOBILE
    return SiteVisit.DEVICE_DESKTOP


def classify_source(referrer: str, utm_source: str = '', utm_medium: str = '') -> str:
    medium = (utm_medium or '').strip().lower()
    source = (utm_source or '').strip().lower()
    paid = medium in {'cpc', 'ppc', 'paid', 'paidsearch', 'ads'}
    host = (urlparse(referrer or '').netloc or '').lower()
    if host.startswith('www.'):
        host = host[4:]
    google = host == 'google.com' or host.endswith('.google.com') or host.startswith(
        'google.'
    )
    if google or source == 'google':
        return SiteVisit.SOURCE_GOOGLE_PAID if paid else SiteVisit.SOURCE_GOOGLE_ORGANIC
    if source or host:
        return SiteVisit.SOURCE_REFERRAL
    return SiteVisit.SOURCE_DIRECT


def geo_from_headers(request) -> tuple[str, str]:
    """City/country from CDN headers (Vercel/Cloudflare) when proxied."""
    meta = request.META
    city = (
        meta.get('HTTP_X_VERCEL_IP_CITY')
        or meta.get('HTTP_CF_IPCITY')
        or meta.get('HTTP_X_APPENGINE_CITY')
        or ''
    )
    country = (
        meta.get('HTTP_X_VERCEL_IP_COUNTRY')
        or meta.get('HTTP_CF_IPCOUNTRY')
        or meta.get('HTTP_X_APPENGINE_COUNTRY')
        or ''
    )
    city = str(city).replace('+', ' ').strip()[:80]
    country = str(country).strip()[:64]
    return city, country


def normalize_path(raw: str) -> str:
    path = str(raw or '').strip() or '/'
    if not path.startswith('/'):
        path = f'/{path}'
    parsed = urlparse(path)
    clean = parsed.path or '/'
    if parsed.query:
        # Keep search query, drop tracking noise.
        qs = parse_qs(parsed.query, keep_blank_values=False)
        keep = {
            k: v
            for k, v in qs.items()
            if k.lower() not in {'utm_source', 'utm_medium', 'utm_campaign', 'gclid', 'fbclid', 'cm_internal'}
        }
        if keep:
            flat = [(k, v[0]) for k, v in keep.items() if v]
            clean = f'{clean}?{urlencode(flat)}'
    return clean[:300]


def normalize_visitor_key(raw: str) -> str:
    key = str(raw or '').strip()
    if _VISITOR_KEY_RE.match(key):
        return key
    return ''


def build_summary(*, days: int = 30, google_only: bool = False) -> dict:
    days = max(1, min(int(days or 30), 180))
    since = timezone.now() - timedelta(days=days)
    qs = SiteVisit.objects.filter(created_at__gte=since, is_internal=False)
    if google_only:
        qs = qs.filter(source=SiteVisit.SOURCE_GOOGLE_ORGANIC)

    totals = {
        'visits': qs.count(),
        'visitors': qs.values('visitor_key').distinct().count(),
        'new_visitors': qs.filter(is_new_visitor=True).values('visitor_key').distinct().count(),
        'google_organic': qs.filter(source=SiteVisit.SOURCE_GOOGLE_ORGANIC).count(),
    }

    by_day = list(
        qs.annotate(day=TruncDate('created_at'))
        .values('day')
        .annotate(visits=Count('id'))
        .order_by('day')
    )
    by_city = list(
        qs.exclude(city='')
        .values('city', 'country')
        .annotate(visits=Count('id'))
        .order_by('-visits')[:20]
    )
    by_device = list(
        qs.values('device').annotate(visits=Count('id')).order_by('-visits')
    )
    by_page = list(
        qs.values('path').annotate(visits=Count('id')).order_by('-visits')[:25]
    )
    recent = list(
        qs.order_by('-created_at').values(
            'created_at',
            'path',
            'source',
            'device',
            'city',
            'country',
            'is_new_visitor',
            'referrer',
        )[:40]
    )
    excluded = list(AnalyticsExcludedIp.objects.values('ip', 'label', 'created_at')[:20])
    return {
        'days': days,
        'google_only': google_only,
        'totals': totals,
        'by_day': by_day,
        'by_city': by_city,
        'by_device': by_device,
        'by_page': by_page,
        'recent': recent,
        'excluded_ips': excluded,
    }


def build_store_engagement() -> dict:
    """DAU/WAU/MAU of browsers that landed on a store.

    One visitor_key counts once per window. Pending clicks, blank keys, and
    internal traffic are excluded. Activity time is landed_at, else converted_at.
    """
    from apps.marketplace.models import OutboundClick

    today = timezone.localdate()
    # 30 chart days plus 29 days of lookback so the first MAU point is complete.
    start = today - timedelta(days=58)
    since = timezone.make_aware(
        datetime.combine(start, time.min),
        timezone.get_current_timezone(),
    )
    clicks = OutboundClick.objects.filter(
        status__in=OutboundClick.counted_statuses(),
        is_internal=False,
    ).exclude(visitor_key='').filter(
        Q(landed_at__gte=since) | Q(converted_at__gte=since) | Q(created_at__gte=since)
    ).only('visitor_key', 'landed_at', 'converted_at', 'created_at')

    by_users = defaultdict(set)
    by_clicks = defaultdict(int)
    for click in clicks.iterator():
        moment = click.landed_at or click.converted_at or click.created_at
        if moment is None:
            continue
        day = timezone.localtime(moment).date()
        if day < start or day > today:
            continue
        by_users[day].add(click.visitor_key)
        by_clicks[day] += 1

    def users_between(end, span):
        ids = set()
        cursor = end - timedelta(days=span - 1)
        while cursor <= end:
            ids |= by_users.get(cursor, set())
            cursor += timedelta(days=1)
        return ids

    def clicks_between(end, span):
        total = 0
        cursor = end - timedelta(days=span - 1)
        while cursor <= end:
            total += by_clicks.get(cursor, 0)
            cursor += timedelta(days=1)
        return total

    series = []
    for offset in range(29, -1, -1):
        day = today - timedelta(days=offset)
        series.append(
            {
                'date': day.isoformat(),
                'dau': len(users_between(day, 1)),
                'wau': len(users_between(day, 7)),
                'mau': len(users_between(day, 30)),
            }
        )

    mau_ids = users_between(today, 30)
    mau_clicks = clicks_between(today, 30)
    average = (
        float(
            (Decimal(mau_clicks) / Decimal(len(mau_ids))).quantize(
                Decimal('0.1'),
                rounding=ROUND_HALF_UP,
            )
        )
        if mau_ids
        else None
    )
    return {
        'dau': series[-1]['dau'],
        'wau': series[-1]['wau'],
        'mau': len(mau_ids),
        'average_activity': average,
        'clicks_30d': mau_clicks,
        'series': series,
    }
