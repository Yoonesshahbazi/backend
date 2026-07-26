"""Resolve per-store scraper endpoints from DB, with STORE_CONFIG fallback."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlparse

from .stores import STORE_CONFIG

_cache: dict[str, dict[str, Any] | None] = {}


def _origin_from_url(url: str) -> str:
    raw = (url or '').strip()
    if not raw:
        return ''
    if not raw.startswith(('http://', 'https://')):
        raw = f'https://{raw}'
    try:
        p = urlparse(raw)
        if p.scheme and p.netloc:
            return f'{p.scheme}://{p.netloc}'.rstrip('/')
    except Exception:
        pass
    return re.sub(r'/wp-json/.*$', '', raw).rstrip('/')


def _synthesize_woo(origin: str) -> dict[str, Any]:
    origin = origin.rstrip('/')
    return {
        'api': f'{origin}/wp-json/wp/v2/product',
        'store_api': f'{origin}/wp-json/wc/store/v1/products',
        'origin': origin,
        'source': 'synthesized',
    }


def resolve_store_adapter(store) -> dict[str, Any] | None:
    """
    Build adapter config for a Store model instance.

    Physical stores never get an adapter — crawl is online-only;
    inventory/price updates for physical sellers are partner-managed.

    Priority:
      1) DB api_base_url / store_api_url / origin_url
      2) Hardcoded STORE_CONFIG[effective_crawler_key]
      3) Synthesize WooCommerce endpoints from origin_url or store.url
    """
    if store is None:
        return None
    if getattr(store, 'store_kind', None) == 'physical':
        return None

    key = (getattr(store, 'effective_crawler_key', None) or store.id or '').strip()
    builtin = STORE_CONFIG.get(key) or STORE_CONFIG.get(store.id) or {}

    origin = (
        _origin_from_url(getattr(store, 'origin_url', '') or '')
        or _origin_from_url(getattr(store, 'url', '') or '')
        or (builtin.get('origin') or '')
    )
    api = (getattr(store, 'api_base_url', '') or '').strip() or (builtin.get('api') or '')
    store_api = (getattr(store, 'store_api_url', '') or '').strip()
    if not store_api and builtin.get('store_api'):
        store_api = builtin['store_api']

    if not api and not store_api and origin:
        synth = _synthesize_woo(origin)
        api = synth['api']
        store_api = synth['store_api']
        source = 'db+synth'
    elif api or store_api or builtin:
        source = 'db' if (getattr(store, 'api_base_url', '') or getattr(store, 'store_api_url', '')) else (
            'builtin' if builtin else 'unknown'
        )
    else:
        return None

    if not origin and api:
        origin = re.sub(r'/wp-json/.*$', '', api).rstrip('/')

    if not api and not store_api:
        return None

    # If only origin/api from synth path missing store_api, still OK (HTML fallback).
    if not api and store_api:
        api = store_api  # search_store prefers store_api first anyway

    return {
        'api': api,
        'store_api': store_api or None,
        'origin': origin,
        'source': source,
        'crawler_key': key,
    }


def clear_store_config_cache() -> None:
    _cache.clear()


def _physical_db_ids(store_ids: list[str]) -> set[str]:
    from apps.marketplace.models import Store

    if not store_ids:
        return set()
    return set(
        Store.objects.filter(
            id__in=store_ids,
            store_kind=Store.KIND_PHYSICAL,
        ).values_list('id', flat=True)
    )


def filter_online_store_ids(store_ids: list[str] | None) -> list[str]:
    """Drop physical store ids before any scrape/discovery work."""
    if not store_ids:
        return []
    physical = _physical_db_ids(list(store_ids))
    return [sid for sid in store_ids if sid not in physical]


def load_store_configs(store_ids: list[str] | None = None) -> dict[str, dict[str, Any]]:
    """Load adapter map for active online crawl stores only (physical excluded)."""
    from apps.marketplace.models import Store

    clear_store_config_cache()
    qs = Store.objects.filter(
        is_active=True,
        crawler_enabled=True,
        store_kind=Store.KIND_ONLINE,
    )
    if store_ids is not None:
        # Even when ids are forced, physical never receives an adapter
        qs = Store.objects.filter(
            id__in=store_ids,
            is_active=True,
            store_kind=Store.KIND_ONLINE,
        )

    out: dict[str, dict[str, Any]] = {}
    for store in qs:
        if not store.crawler_enabled and store_ids is None:
            _cache[store.id] = None
            continue
        cfg = resolve_store_adapter(store)
        _cache[store.id] = cfg
        if cfg:
            out[store.id] = cfg

    # Explicitly cache physical ids as None so get_store_config never scrapes them
    if store_ids is not None:
        for pid in _physical_db_ids(list(store_ids)):
            _cache[pid] = None
    return out


def get_store_config(store_id: str) -> dict[str, Any] | None:
    """Return cached adapter, or resolve once from DB / builtin. Physical → None."""
    if store_id in _cache:
        return _cache[store_id]

    from apps.marketplace.models import Store

    store = Store.objects.filter(id=store_id).first()
    if store:
        if store.store_kind == Store.KIND_PHYSICAL:
            _cache[store_id] = None
            return None
        cfg = resolve_store_adapter(store)
        _cache[store_id] = cfg
        return cfg

    # No DB row: builtin online adapters only (never invent crawl for physical)
    builtin = STORE_CONFIG.get(store_id)
    if builtin:
        cfg = {
            'api': builtin['api'],
            'store_api': builtin.get('store_api'),
            'origin': builtin.get('origin') or '',
            'source': 'builtin',
            'crawler_key': store_id,
        }
        _cache[store_id] = cfg
        return cfg

    _cache[store_id] = None
    return None
