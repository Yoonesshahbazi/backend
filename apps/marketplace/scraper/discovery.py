"""Discover new legal-account games from store catalogs during daily sync."""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Callable

from django.utils.text import slugify

from apps.catalog.models import Game

from .matching import (
    fold_for_catalog,
    is_legal_account_title,
    normalize,
    strip_tags,
    version_mismatch,
)
from .store_config import filter_online_store_ids, get_store_config
from .stores import STORE_CONFIG, search_store
from .throttle import polite_pause

logger = logging.getLogger(__name__)

DISCOVERY_QUERIES = [
    'اکانت قانونی PS5',
    'اکانت قانونی ps5',
    'اکانت قانونی پلی استیشن',
    'اکانت قانونی xbox',
    'اکانت قانونی ایکس باکس',
]

NOISE = re.compile(
    r'اکانت\s*قانونی|legal\s*account|خرید|برای|ظرفیت\s*[123۱۲۳]|'
    r'ظرفیت\s*(اول|دوم|سوم|یک|دو|سه|اشتراکی|فول)|اشتراکی|فول|'
    r'ps5|ps4|playstation|پلی\s*استیشن|xbox|ایکس\s*باکس|'
    r'آنلاین|آفلاین|dedicated|shared',
    re.I,
)

# Titles that are too generic for auto-catalog
GENERIC_TITLE = re.compile(
    r'^(game|بازی|account|اکانت|ps5|xbox|playstation)$',
    re.I,
)

# Deleted add-on SKUs — do not recreate on the next discover pass.
BLOCKED_DISCOVERY_IDS = frozenset(
    {
        'ps-mortal-kombat-1-definitive-edition-upgrade-full-dlc',
    }
)


def _guess_console(title: str) -> str:
    n = normalize(title)
    if re.search(r'xbox|ایکس باکس', n) and not re.search(r'ps5|playstation|پلی', n):
        return 'xbox'
    return 'playstation'


def _extract_game_title(product_title: str) -> str | None:
    if not is_legal_account_title(product_title):
        return None
    t = strip_tags(product_title)
    t = re.sub(r'^\s*خرید\s+', '', t)
    t = re.sub(r'اکانت\s*قانونی\s*', '', t, flags=re.I)
    t = NOISE.sub(' ', t)
    t = re.sub(r'\s+', ' ', t).strip(' -_|')
    # Prefer Latin title chunk if present
    latin = re.search(r"[A-Za-z][A-Za-z0-9:'’.\- ]{2,80}", t)
    if latin:
        title = latin.group(0).strip(' -_|')
    else:
        title = t
    title = re.sub(r'\s+', ' ', title).strip()
    if len(title) < 3:
        return None
    # Wave 5: require a meaningful Latin name for auto-created games
    if not re.search(r'[A-Za-z]{3,}', title):
        return None
    if GENERIC_TITLE.match(title.strip()):
        return None
    if len(title) < 4:
        return None
    return title[:255]


def _make_game_id(title: str, console: str) -> str:
    base = slugify(unicodedata.normalize('NFKD', title))
    if not base:
        base = slugify(normalize(title).replace(' ', '-')) or 'game'
    prefix = 'xb' if console == 'xbox' else 'ps'
    gid = f'{prefix}-{base}'[:64]
    return gid


def _unique_discovery_queries(queries: list[str] | None = None) -> list[str]:
    """Drop queries that normalize to the same string (PS5 vs ps5)."""
    seen: set[str] = set()
    out: list[str] = []
    for q in queries or DISCOVERY_QUERIES:
        key = normalize(q)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(q)
    return out


def _title_matches_existing(title: str, games: list[Game]) -> Game | None:
    folded = fold_for_catalog(title)
    tokens = [t for t in folded.split() if len(t) > 2]
    if not tokens:
        return None
    for g in games:
        g_folded = fold_for_catalog(g.title)
        if not g_folded:
            continue
        # Never treat a different sequel/year as the same catalog game
        if version_mismatch(g.title, title):
            continue
        if folded == g_folded:
            return g
        overlap = sum(1 for t in tokens if t in g_folded)
        coverage = overlap / max(len(tokens), 1)
        # Wave 5: slightly stricter overlap to reduce duplicate/junk discovery
        if coverage >= 0.85 or folded in g_folded or g_folded in folded:
            return g
    return None


def discover_new_games(
    store_ids: list[str] | None = None,
    log: Callable[[str], None] | None = None,
    max_new: int = 40,
    progress: Callable[[dict], None] | None = None,
) -> list[Game]:
    """
    Scan store search for legal-account products and create missing Game rows.
    Returns newly created games.
    """
    emit = log or (lambda msg: logger.info(msg))
    if store_ids is None:
        # Prefer active online crawlable stores from DB; fallback to builtins.
        from apps.marketplace.models import Store

        store_ids = list(
            Store.objects.filter(
                is_active=True,
                crawler_enabled=True,
                store_kind=Store.KIND_ONLINE,
            )
            .order_by('id')
            .values_list('id', flat=True)
        ) or list(STORE_CONFIG.keys())
    else:
        store_ids = filter_online_store_ids(store_ids)
    existing = list(Game.objects.all())
    created: list[Game] = []
    seen_titles: set[str] = set()
    total_stores = max(len(store_ids), 1)

    emit(f'Discovering new games from {len(store_ids)} online stores...')

    for idx, store_id in enumerate(store_ids, start=1):
        if progress:
            progress(
                {
                    'discover_index': idx - 1,
                    'discover_total': total_stores,
                    'store_id': store_id,
                }
            )
        cfg = get_store_config(store_id)
        if not cfg:
            emit(f'  - discover skip {store_id}: no adapter')
            if progress:
                progress(
                    {
                        'discover_index': idx,
                        'discover_total': total_stores,
                        'store_id': store_id,
                    }
                )
            continue
        emit(f'  · discover scan {store_id}…')
        for q in _unique_discovery_queries():
            try:
                products = search_store(store_id, q, per_page=20, cfg=cfg)
            except Exception as e:
                emit(f'  ! discover {store_id}: {e}')
                polite_pause(1.6)
                continue
            polite_pause(1.15)

            for p in products:
                title_obj = p.get('title') or {}
                if isinstance(title_obj, dict):
                    raw = title_obj.get('rendered') or ''
                else:
                    raw = title_obj or p.get('name') or ''
                product_title = strip_tags(raw)
                game_title = _extract_game_title(product_title)
                if not game_title:
                    continue
                key = normalize(game_title)
                if key in seen_titles:
                    continue
                seen_titles.add(key)

                if _title_matches_existing(game_title, existing):
                    continue

                console = _guess_console(product_title)
                gid = _make_game_id(game_title, console)
                if gid in BLOCKED_DISCOVERY_IDS:
                    continue
                hit = Game.objects.filter(pk=gid).first()
                if hit:
                    # Same slug = same catalog row (Yōtei vs Yotei). Only suffix
                    # when the existing row is a different sequel/year.
                    if not version_mismatch(hit.title, game_title):
                        continue
                    suffix = 2
                    original = gid
                    gid = f'{original[:60]}-{suffix}'
                    while Game.objects.filter(pk=gid).exists():
                        suffix += 1
                        gid = f'{original[:60]}-{suffix}'

                platforms = ['xbox'] if console == 'xbox' else ['ps5']
                from apps.catalog.services_titles import resolve_title_fa

                game = Game.objects.create(
                    id=gid,
                    title=game_title,
                    title_fa=resolve_title_fa(
                        game_title, game_title, translate=True
                    )[:255],
                    console=console,
                    platforms=platforms,
                    trending=False,
                    featured=False,
                    legal_account=True,
                    description='',
                )
                try:
                    from apps.catalog.cover_middleware import after_game_persisted
                    from apps.catalog.services_covers import ensure_game_cover

                    # Cheap only on the discovery hot path; remote in background.
                    ensure_game_cover(game, allow_remote=False)
                    after_game_persisted(game.id)
                except Exception:
                    pass
                try:
                    # Skip slow Steam/PS/Wikipedia story fetch during discovery —
                    # admin create/update and repair cron can fill later.
                    game.description = (
                        f'کشف‌شده از فروشگاه‌ها — {product_title[:200]}'
                    )
                    game.save(update_fields=['description', 'updated_at'])
                except Exception:
                    pass
                existing.append(game)
                created.append(game)
                emit(f'  + new game {gid} ← {product_title[:80]}')
                if len(created) >= max_new:
                    emit(f'Discovery capped at {max_new} new games')
                    if progress:
                        progress(
                            {
                                'discover_index': total_stores,
                                'discover_total': total_stores,
                                'store_id': store_id,
                            }
                        )
                    return created

        if progress:
            progress(
                {
                    'discover_index': idx,
                    'discover_total': total_stores,
                    'store_id': store_id,
                }
            )

    emit(f'Discovery done: {len(created)} new games')
    if progress:
        progress(
            {
                'discover_index': total_stores,
                'discover_total': total_stores,
                'store_id': '',
            }
        )
    return created
