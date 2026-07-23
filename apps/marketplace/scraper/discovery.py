"""Discover new legal-account games from store catalogs during daily sync."""
from __future__ import annotations

import logging
import re
import unicodedata
from typing import Callable

from django.utils.text import slugify

from apps.catalog.models import Game

from .http import sleep
from .matching import is_legal_account_title, normalize, strip_tags
from .stores import STORE_CONFIG, search_store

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
    # drop leftover Persian-only noise shorter than useful game names
    if not re.search(r'[A-Za-z]{3,}', title) and len(title) < 6:
        return None
    return title[:255]


def _make_game_id(title: str, console: str) -> str:
    base = slugify(unicodedata.normalize('NFKD', title))
    if not base:
        base = slugify(normalize(title).replace(' ', '-')) or 'game'
    prefix = 'xb' if console == 'xbox' else 'ps'
    gid = f'{prefix}-{base}'[:64]
    return gid


def _title_matches_existing(title: str, games: list[Game]) -> Game | None:
    tokens = [t for t in normalize(title).split() if len(t) > 2]
    if not tokens:
        return None
    for g in games:
        g_tokens = [t for t in normalize(g.title).split() if len(t) > 2]
        if not g_tokens:
            continue
        overlap = sum(1 for t in tokens if t in normalize(g.title))
        coverage = overlap / max(len(tokens), 1)
        if coverage >= 0.8 or normalize(title) in normalize(g.title) or normalize(g.title) in normalize(title):
            return g
    return None


def discover_new_games(
    store_ids: list[str] | None = None,
    log: Callable[[str], None] | None = None,
    max_new: int = 40,
) -> list[Game]:
    """
    Scan store search for legal-account products and create missing Game rows.
    Returns newly created games.
    """
    emit = log or (lambda msg: logger.info(msg))
    store_ids = store_ids or list(STORE_CONFIG.keys())
    existing = list(Game.objects.all())
    created: list[Game] = []
    seen_titles: set[str] = set()

    emit(f'Discovering new games from {len(store_ids)} stores...')

    for store_id in store_ids:
        if store_id not in STORE_CONFIG:
            continue
        for q in DISCOVERY_QUERIES:
            try:
                products = search_store(store_id, q, per_page=20)
            except Exception as e:
                emit(f'  ! discover {store_id}: {e}')
                sleep(400)
                continue
            sleep(280)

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
                if Game.objects.filter(pk=gid).exists():
                    continue
                # collision with different title
                suffix = 2
                original = gid
                while Game.objects.filter(pk=gid).exists():
                    gid = f'{original[:60]}-{suffix}'
                    suffix += 1

                platforms = ['xbox'] if console == 'xbox' else ['ps5']
                game = Game.objects.create(
                    id=gid,
                    title=game_title,
                    title_fa=game_title,
                    console=console,
                    platforms=platforms,
                    trending=False,
                    featured=False,
                    legal_account=True,
                    description=f'کشف‌شده از فروشگاه‌ها — {product_title[:200]}',
                )
                existing.append(game)
                created.append(game)
                emit(f'  + new game {gid} ← {product_title[:80]}')
                if len(created) >= max_new:
                    emit(f'Discovery capped at {max_new} new games')
                    return created

    emit(f'Discovery done: {len(created)} new games')
    return created
