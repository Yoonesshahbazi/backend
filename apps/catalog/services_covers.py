"""Repair / fetch game cover URLs.

Admin uploads under durable /media (Railway Volume or S3) are source of truth
and must never be rewritten to static /covers or Steam.

Telegram shop promo images (telesco / media/covers/tg-*) must never be used
as catalog covers — clear them and fill via inheritance or cheap sources.
"""
from __future__ import annotations

import logging
import re
import threading
import time
from pathlib import Path
from typing import Optional

from django.conf import settings
from django.db import close_old_connections
from django.db.models import Q

from apps.catalog.models import Game
from apps.common.media_service import is_durable_media, is_ephemeral_media_url

logger = logging.getLogger(__name__)

# Cap concurrent remote cover jobs so crawl/discovery never starves gunicorn.
_REMOTE_COVER_SEM = threading.Semaphore(1)
_REMOTE_COVER_LOCK = threading.Lock()
_REMOTE_COVER_INFLIGHT: set[str] = set()

# Strip edition noise so Ultimate Plus can inherit from base FC 27, etc.
_EDITION_SUFFIX_RE = re.compile(
    r'\s*[-:]?\s*('
    r'standard edition|digital deluxe(?: edition)?|deluxe edition|'
    r'champions edition|cross[- ]gen bundle|family bundle|'
    r'complete edition|ultimate(?: plus)?(?: edition)?|gold edition|'
    r'game of the year(?: edition)?|goty|plus edition'
    r')\s*$',
    re.I,
)
_SLUG_EDITION_RE = re.compile(
    r'-(?:'
    r'standard(?:-edition)?|digital-deluxe(?:-edition)?|deluxe(?:-edition)?|'
    r'champions(?:-edition)?|cross-gen-bundle|family-bundle|'
    r'complete(?:-edition)?|ultimate(?:-plus)?(?:-edition)?|gold(?:-edition)?|'
    r'goty|plus(?:-edition)?'
    r')$',
    re.I,
)


def _front_covers_dir() -> Path:
    configured = getattr(settings, 'FRONT_COVERS_DIR', '') or ''
    if configured:
        return Path(configured)
    return Path(__file__).resolve().parents[3] / 'front' / 'public' / 'covers'


def local_static_cover(game_id: str, covers_dir: Path | None = None) -> str:
    root = covers_dir or _front_covers_dir()
    for ext in ('.jpg', '.jpeg', '.png', '.webp'):
        name = f'{game_id}{ext}'
        if (root / name).exists():
            return f'/covers/{name}'
    return ''


def is_store_promo_cover(cover: str) -> bool:
    """True for Telegram shop / telesco promo images (not official art)."""
    c = (cover or '').strip().lower()
    if not c:
        return False
    if 'telesco.pe' in c:
        return True
    if '/media/covers/tg-' in c:
        return True
    # Absolute URL pointing at our media tg covers
    try:
        from urllib.parse import urlparse

        path = (urlparse(c).path or '').lower()
        if path.startswith('/media/covers/tg-'):
            return True
    except Exception:
        pass
    return False


def is_good_catalog_cover(cover: str) -> bool:
    """Cover suitable to show / inherit (not empty, not shop promo)."""
    c = (cover or '').strip()
    if not c:
        return False
    if is_store_promo_cover(c):
        return False
    return True


def is_admin_media_cover(cover: str) -> bool:
    """True for API-uploaded media paths (admin source of truth)."""
    c = (cover or '').strip()
    if not c:
        return False
    # Telegram promo dumps under /media/covers/tg-* are NOT admin art.
    if is_store_promo_cover(c):
        return False
    if c.startswith('/media/'):
        return True
    try:
        from urllib.parse import urlparse

        return (urlparse(c).path or '').startswith('/media/')
    except Exception:
        return False


def needs_cover_repair(cover: str, *, empty_only: bool = False) -> bool:
    c = (cover or '').strip()
    if not c:
        return True
    # Always replace shop promo images, even in empty_only mode.
    if is_store_promo_cover(c):
        return True
    if empty_only:
        return False
    # Never rewrite a durable admin upload that still exists on disk/S3.
    if is_admin_media_cover(c) and is_durable_media() and not is_ephemeral_media_url(c):
        return False
    if is_ephemeral_media_url(c):
        return True
    return False


def cover_match_key(game: Game) -> str:
    """Normalized title key without edition suffixes."""
    from apps.marketplace.scraper.matching import normalize

    raw = (game.title or game.title_fa or '').strip()
    cleaned = _EDITION_SUFFIX_RE.sub('', raw).strip(' -:')
    cleaned = re.sub(r'\s+20\d{2}\s*$', '', cleaned).strip()
    return normalize(cleaned) or normalize(raw) or ''


def slug_base_key(game_id: str) -> str:
    """Strip edition suffixes from game id (keeps ps-/xb- prefix)."""
    base = (game_id or '').strip()
    prev = None
    while prev != base:
        prev = base
        base = _SLUG_EDITION_RE.sub('', base)
    return base


def build_cover_donor_index() -> tuple[
    dict[str, tuple[str, str]], dict[str, tuple[str, str]]
]:
    """Map console:titleKey / console:slugBase → (cover URL, donor title)."""
    by_key: dict[str, tuple[str, str]] = {}
    by_slug: dict[str, tuple[str, str]] = {}
    qs = Game.objects.exclude(cover='').only(
        'id', 'title', 'title_fa', 'console', 'cover'
    )
    for g in qs.iterator():
        if not is_good_catalog_cover(g.cover):
            continue
        cover = g.cover.strip()
        donor_title = (g.title or g.title_fa or '').strip()
        console = g.console or 'playstation'
        key = cover_match_key(g)
        if key:
            by_key.setdefault(f'{console}:{key}', (cover, donor_title))
        slug = slug_base_key(g.id)
        if slug:
            by_slug.setdefault(f'{console}:{slug}', (cover, donor_title))
    return by_key, by_slug


def lookup_inheritable_cover_with_title(
    game: Game,
    *,
    by_key: Optional[dict[str, tuple[str, str]]] = None,
    by_slug: Optional[dict[str, tuple[str, str]]] = None,
) -> tuple[str, str]:
    """(cover, donor title) from a sibling edition, or ('', '').

    Rejects donors with a different year/sequel/edition scope
    (FC 25 must not inherit FC 27; a single game must not inherit trilogy art).
    """
    from apps.catalog.image_pipeline import cover_title_reason

    if by_key is None or by_slug is None:
        by_key, by_slug = build_cover_donor_index()
    game_title = (game.title or game.title_fa or '').strip()
    console = game.console or 'playstation'

    def _accept(hit: tuple[str, str] | None) -> tuple[str, str]:
        if not hit:
            return '', ''
        cover, donor_title = hit
        if not is_good_catalog_cover(cover):
            return '', ''
        if game_title and donor_title and cover_title_reason(game_title, donor_title):
            return '', ''
        return cover, donor_title

    slug = slug_base_key(game.id)
    if slug:
        found = _accept(by_slug.get(f'{console}:{slug}'))
        if found[0]:
            return found
    key = cover_match_key(game)
    if key:
        found = _accept(by_key.get(f'{console}:{key}'))
        if found[0]:
            return found
    return '', ''


def lookup_inheritable_cover(
    game: Game,
    *,
    by_key: Optional[dict[str, tuple[str, str]]] = None,
    by_slug: Optional[dict[str, tuple[str, str]]] = None,
) -> str:
    """Find a sibling edition's good cover. Builds index if not provided."""
    return lookup_inheritable_cover_with_title(
        game, by_key=by_key, by_slug=by_slug
    )[0]


def _persist_cover_if_needed(game: Game, cover_url: str) -> str:
    """Compress+store remote covers into /media; keep local paths as-is."""
    from apps.common.media_service import materialize_cover_url

    return materialize_cover_url(cover_url, game_id=str(game.id or 'cover'))


def ensure_game_cover_cheap(
    game: Game,
    *,
    by_key: Optional[dict[str, tuple[str, str]]] = None,
    by_slug: Optional[dict[str, tuple[str, str]]] = None,
    covers_dir: Path | None = None,
) -> bool:
    """Fill cover without remote Steam/PS calls. Returns True if cover is good."""
    if is_good_catalog_cover(game.cover):
        return True

    changed = False
    if is_store_promo_cover(game.cover):
        game.cover = ''
        changed = True

    static = local_static_cover(game.id, covers_dir)
    if static:
        game.cover = static
        close_old_connections()
        game.save(update_fields=['cover', 'updated_at'])
        return True

    inherited = lookup_inheritable_cover(game, by_key=by_key, by_slug=by_slug)
    if inherited:
        # Persist remote CDN donors into compressed /media once.
        game.cover = _persist_cover_if_needed(game, inherited)[:500]
        close_old_connections()
        game.save(update_fields=['cover', 'updated_at'])
        return is_good_catalog_cover(game.cover)

    if changed:
        close_old_connections()
        game.save(update_fields=['cover', 'updated_at'])
    return False


def ensure_game_cover_remote(
    game: Game,
    *,
    budget_seconds: float = 60.0,
) -> bool:
    """Cover middleware run: console source → version/edition gate → quality → WebP."""
    if is_good_catalog_cover(game.cover):
        return True
    from apps.catalog.cover_middleware import resolve_and_store_cover

    close_old_connections()
    result = resolve_and_store_cover(
        game, force=True, budget_seconds=budget_seconds
    )
    return bool(result.get('ok') and result.get('path'))


def ensure_game_cover(
    game: Game,
    *,
    allow_remote: bool = False,
    budget_seconds: float = 60.0,
    by_key: Optional[dict[str, tuple[str, str]]] = None,
    by_slug: Optional[dict[str, tuple[str, str]]] = None,
    covers_dir: Path | None = None,
) -> bool:
    """Cheap fill first; optionally console-aware remote fetch (max budget_seconds)."""
    if ensure_game_cover_cheap(
        game, by_key=by_key, by_slug=by_slug, covers_dir=covers_dir
    ):
        return True
    if not allow_remote:
        return False
    return ensure_game_cover_remote(game, budget_seconds=budget_seconds)


def enqueue_game_cover_remote(
    game_id: str,
    *,
    budget_seconds: float = 45.0,
) -> bool:
    """Fire-and-forget remote cover fetch (does not block the caller).

    Returns True if a background job was scheduled (or already in flight).
    """
    gid = (game_id or '').strip()
    if not gid:
        return False

    with _REMOTE_COVER_LOCK:
        if gid in _REMOTE_COVER_INFLIGHT:
            return True
        _REMOTE_COVER_INFLIGHT.add(gid)

    def _run(target_id: str = gid, budget: float = budget_seconds) -> None:
        from apps.catalog.cover_middleware import (
            needs_cover_resolve,
            resolve_and_store_cover,
        )

        close_old_connections()
        try:
            with _REMOTE_COVER_SEM:
                game = (
                    Game.objects.filter(pk=target_id)
                    .select_related('cover_asset')
                    .first()
                )
                # Re-checked here: the cover may have been fixed while queued.
                if not game or not needs_cover_resolve(game):
                    return
                resolve_and_store_cover(game, force=True, budget_seconds=budget)
        except Exception:
            logger.exception('background cover fetch failed for %s', target_id)
        finally:
            with _REMOTE_COVER_LOCK:
                _REMOTE_COVER_INFLIGHT.discard(target_id)
            close_old_connections()

    threading.Thread(
        target=_run, name=f'cover-fetch-{gid[:24]}', daemon=True
    ).start()
    return True


def materialize_hotlinked_covers(*, limit: int = 80, log=None) -> dict:
    """Download+compress http(s) covers; clear dead hotlinks so they can be re-fetched."""
    from apps.common.media_service import is_durable_media, save_remote_image

    emit = log or (lambda msg: logger.info(msg))
    done = 0
    cleared_dead = 0
    failed = 0
    checked = 0
    if not is_durable_media():
        return {
            'checked': 0,
            'materialized': 0,
            'cleared_dead': 0,
            'failed': 0,
            'skipped': 'not_durable',
        }

    qs = (
        Game.objects.filter(cover__startswith='http')
        .order_by('title')
        .only('id', 'cover')
    )
    for game in qs.iterator():
        if checked >= limit:
            break
        checked += 1
        if is_store_promo_cover(game.cover):
            game.cover = ''
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            cleared_dead += 1
            continue
        saved = save_remote_image(
            game.cover, folder='covers', stem=str(game.id or 'cover')
        )
        path = (saved.get('path') or '').strip()
        if saved.get('ok') and path.startswith('/media/'):
            game.cover = path[:500]
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            done += 1
            emit(f'  ✓ materialize {game.id}')
        else:
            # Dead CDN / 404 — blank so console-aware resolver can refill.
            game.cover = ''
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            cleared_dead += 1
            failed += 1
            emit(f'  ! dead hotlink cleared {game.id}')
    return {
        'checked': checked,
        'materialized': done,
        'cleared_dead': cleared_dead,
        'failed': failed,
    }


def clear_store_promo_covers(*, log=None) -> dict:
    """Blank out Telegram/telesco promo covers so inheritance can run."""
    emit = log or (lambda msg: logger.info(msg))
    cleared = 0
    qs = Game.objects.exclude(cover='').only('id', 'cover')
    for game in qs.iterator():
        if not is_store_promo_cover(game.cover):
            continue
        game.cover = ''
        close_old_connections()
        game.save(update_fields=['cover', 'updated_at'])
        cleared += 1
        emit(f'  cleared promo cover: {game.id}')
    return {'cleared': cleared}


def inherit_missing_covers(*, limit: int = 2000, log=None) -> dict:
    """Fill empty covers from sibling editions / static files only."""
    emit = log or (lambda msg: logger.info(msg))
    by_key, by_slug = build_cover_donor_index()
    covers_dir = _front_covers_dir()
    filled = 0
    checked = 0
    still_empty = 0
    qs = Game.objects.filter(Q(cover='') | Q(cover__isnull=True)).order_by('title')
    # Also include promo covers that somehow remain
    promo_ids = []
    for g in Game.objects.exclude(cover='').only('id', 'cover').iterator():
        if is_store_promo_cover(g.cover):
            promo_ids.append(g.id)
    if promo_ids:
        qs = Game.objects.filter(Q(cover='') | Q(id__in=promo_ids)).order_by('title')

    for game in qs.iterator():
        if checked >= limit:
            break
        checked += 1
        ok = ensure_game_cover_cheap(
            game, by_key=by_key, by_slug=by_slug, covers_dir=covers_dir
        )
        if ok:
            filled += 1
            emit(f'  ✓ inherit/static {game.id}')
            # Newly filled covers can donate to later siblings in same run
            console = game.console or 'playstation'
            donor = (
                game.cover.strip(),
                (game.title or game.title_fa or '').strip(),
            )
            key = cover_match_key(game)
            if key:
                by_key.setdefault(f'{console}:{key}', donor)
            slug = slug_base_key(game.id)
            if slug:
                by_slug.setdefault(f'{console}:{slug}', donor)
        else:
            still_empty += 1
    return {
        'checked': checked,
        'filled': filled,
        'still_empty': still_empty,
    }


def sanitize_game_covers(*, log=None) -> dict:
    """Clear shop promo covers, then inherit/static fill. No remote APIs."""
    emit = log or (lambda msg: logger.info(msg))
    emit('clearing store promo covers…')
    cleared = clear_store_promo_covers(log=emit)
    emit('inheriting covers from sibling editions…')
    inherited = inherit_missing_covers(log=emit)
    emit('materializing hotlinked covers into compressed /media…')
    materialized = materialize_hotlinked_covers(limit=80, log=emit)
    return {**cleared, **inherited, **materialized}


def resolve_remote_cover_url(game: Game, *, budget_seconds: float = 60.0) -> str:
    """Console-aware cover URL (PS Store / Steam) within a hard per-game budget."""
    from apps.catalog.services_cover_fetch import resolve_cover_url_for_game

    return resolve_cover_url_for_game(game, budget_seconds=budget_seconds)


def repair_game_covers(
    *,
    limit: int = 500,
    force: bool = False,
    remote: bool = True,
    remote_limit: int = 25,
    empty_only: bool = False,
    log=None,
) -> dict:
    """Fill empty / promo / dead covers.

    Order: keep admin media → local static → inherit sibling → optional remote.
    Remote Steam calls are capped by remote_limit to avoid heavy scrapes.
    """
    emit = log or (lambda msg: logger.info(msg))
    covers_dir = _front_covers_dir()
    # When media storage is durable, default to empty-only unless force=True.
    # Promo covers still qualify via needs_cover_repair.
    if is_durable_media() and not force:
        empty_only = True

    by_key, by_slug = build_cover_donor_index()
    qs = Game.objects.all().order_by('title')
    fixed_static = 0
    fixed_inherited = 0
    fixed_remote = 0
    cleared_promo = 0
    skipped = 0
    failed = 0
    checked = 0
    preserved_media = 0
    remote_used = 0

    for game in qs.iterator():
        if checked >= limit:
            break
        checked += 1

        if (
            is_admin_media_cover(game.cover)
            and not is_ephemeral_media_url(game.cover)
            and not force
        ):
            preserved_media += 1
            skipped += 1
            continue

        if not force and not needs_cover_repair(game.cover, empty_only=empty_only):
            skipped += 1
            continue

        if is_store_promo_cover(game.cover):
            game.cover = ''
            cleared_promo += 1

        static = local_static_cover(game.id, covers_dir)
        if static:
            game.cover = static
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            fixed_static += 1
            emit(f'  ✓ {game.id} → {static}')
            continue

        inherited = lookup_inheritable_cover(
            game, by_key=by_key, by_slug=by_slug
        )
        if inherited:
            game.cover = _persist_cover_if_needed(game, inherited)[:500]
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            fixed_inherited += 1
            emit(f'  ✓ {game.id} → inherit')
            continue

        if not remote or remote_used >= max(0, int(remote_limit)):
            if not game.cover:
                close_old_connections()
                game.save(update_fields=['cover', 'updated_at'])
            failed += 1
            continue

        try:
            url = resolve_remote_cover_url(game, budget_seconds=60.0)
        except Exception as exc:
            emit(f'  ! {game.id}: {exc}')
            url = ''
        remote_used += 1
        if url:
            game.cover = _persist_cover_if_needed(game, url)[:500]
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            fixed_remote += 1
            src = 'ps' if (game.console or '') == 'playstation' else 'steam'
            emit(f'  ✓ {game.id} → {src}+compress')
            console = game.console or 'playstation'
            donor = (
                game.cover.strip(),
                (game.title or game.title_fa or '').strip(),
            )
            key = cover_match_key(game)
            if key and is_good_catalog_cover(game.cover):
                by_key.setdefault(f'{console}:{key}', donor)
            slug = slug_base_key(game.id)
            if slug and is_good_catalog_cover(game.cover):
                by_slug.setdefault(f'{console}:{slug}', donor)
        else:
            if not (game.cover or '').strip():
                close_old_connections()
                game.save(update_fields=['cover', 'updated_at'])
            failed += 1
            emit(f'  ! {game.id}: no cover within 60s — skip')
        time.sleep(0.15)

    return {
        'checked': checked,
        'fixed_static': fixed_static,
        'fixed_inherited': fixed_inherited,
        'fixed_remote': fixed_remote,
        'cleared_promo': cleared_promo,
        'skipped': skipped,
        'failed': failed,
        'preserved_media': preserved_media,
        'remote_used': remote_used,
        'empty_only': empty_only,
        'durable_media': is_durable_media(),
        'covers_dir': str(covers_dir),
    }
