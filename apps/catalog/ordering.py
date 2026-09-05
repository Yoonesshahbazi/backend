"""Shared catalog ordering for site + admin (single source of truth)."""
import random

from django.core.cache import cache
from django.db.models import Case, Count, F, IntegerField, Min, Q, Value, When
from django.utils import timezone

from apps.catalog.models import Game


def stock_offer_q(store_kind=None, store_id=None):
    """Q for in-stock offers, optionally scoped to a kind and/or one store."""
    q = Q(offers__in_stock=True)
    if store_id:
        q &= Q(offers__store_id=store_id)
    if store_kind:
        q &= Q(offers__store__store_kind=store_kind)
    return q


def annotate_catalog_sort(qs=None, store_kind=None, store_id=None):
    """
    Sort rules (site & admin):
      1) In-stock games first, out-of-stock after
      2) Among in-stock: lowest best price first
      3) Title as stable tie-breaker

    When store_kind is set, stock/min_price only count offers from that kind
    (online vs physical stay separate channels).
    When store_id is set (store hub), only that store's offers count — so
    GameplayIran is not sorted/priced by Hajigame.
    """
    if qs is None:
        qs = Game.objects.all()
    stock_q = stock_offer_q(store_kind, store_id=store_id)
    return qs.annotate(
        stock_count=Count('offers', filter=stock_q),
        min_price=Min('offers__price', filter=stock_q),
        has_stock=Case(
            When(stock_count__gt=0, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        ),
    )


def catalog_ordered(qs=None, store_kind=None, store_id=None):
    return annotate_catalog_sort(
        qs, store_kind=store_kind, store_id=store_id
    ).order_by(
        'has_stock',
        F('min_price').asc(nulls_last=True),
        'title',
    )


POPULAR_SHUFFLE_LIMIT = 15


def _in_stock_game_ids(qs, store_kind=None):
    """
    In-stock game id pool for popular shuffle.
    Cached briefly so homepage popular does not re-scan offers every request.

    Never cache an empty pool — a transient sync/outage must not blank the
    home «پرطرفدار» grid for the full TTL.
    """
    import hashlib

    kind_key = store_kind or 'all'
    # Stable fingerprint when callers narrow by console etc.
    qs_key = str(qs.query) if qs is not None else 'all'
    qs_fp = hashlib.md5(qs_key.encode('utf-8'), usedforsecurity=False).hexdigest()[:12]
    cache_key = f'catalog:in_stock_ids:v1:{kind_key}:{qs_fp}'
    ids = cache.get(cache_key)
    if ids is not None:
        return ids
    base = (qs if qs is not None else Game.objects.all()).filter(
        stock_offer_q(store_kind)
    ).distinct()
    ids = list(base.values_list('id', flat=True))
    if ids:
        cache.set(cache_key, ids, timeout=120)
    return ids


def popular_hourly_shuffled(qs=None, store_kind=None, limit=POPULAR_SHUFFLE_LIMIT):
    """
    Home «پرطرفدار»: shuffle among ALL in-stock games (ignore Game.popular flag),
    take `limit` (default 15), reshuffled once per Asia/Tehran hour.
    """
    if qs is None:
        qs = Game.objects.all()

    ids = _in_stock_game_ids(qs, store_kind=store_kind)
    if not ids:
        return qs.none()

    hour_key = timezone.localtime().strftime('%Y%m%d%H')
    kind_key = store_kind or 'all'
    # v2: full in-stock pool (not Game.popular flag) capped at limit
    cache_key = f'catalog:popular_shuffle:v2:{kind_key}:{hour_key}:{limit}'
    ordered = cache.get(cache_key)
    if ordered is None:
        pool = list(ids)
        random.Random(f'popular:v2:{hour_key}:{kind_key}').shuffle(pool)
        ordered = pool[:limit]
        if ordered:
            cache.set(cache_key, ordered, timeout=3700)

    id_set = set(ids)
    ordered = [gid for gid in ordered if gid in id_set]
    # Top up if some cached ids went out of stock
    if len(ordered) < limit:
        extras = [gid for gid in ids if gid not in ordered]
        random.Random(f'popular:v2:fill:{hour_key}:{kind_key}').shuffle(extras)
        ordered.extend(extras[: max(0, limit - len(ordered))])

    ordered = ordered[:limit]
    if not ordered:
        return qs.none()

    preserved = Case(
        *[When(pk=pk, then=pos) for pos, pk in enumerate(ordered)],
        output_field=IntegerField(),
    )
    # Avoid re-joining the full in-stock filter; ordered ids are already stocked.
    return (
        qs.filter(pk__in=ordered)
        .distinct()
        .annotate(_popular_ord=preserved)
        .order_by('_popular_ord')
    )
