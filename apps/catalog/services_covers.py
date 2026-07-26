"""Repair / fetch game cover URLs.

Admin uploads under durable /media (Railway Volume or S3) are source of truth
and must never be rewritten to static /covers or Steam.
"""
from __future__ import annotations

import logging
import time
from pathlib import Path

from django.conf import settings
from django.db import close_old_connections

from apps.catalog.models import Game
from apps.common.media_service import is_durable_media, is_ephemeral_media_url

logger = logging.getLogger(__name__)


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


def is_admin_media_cover(cover: str) -> bool:
    """True for API-uploaded media paths (admin source of truth)."""
    c = (cover or '').strip()
    if not c:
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
    if empty_only:
        return False
    # Never rewrite a durable admin upload that still exists on disk/S3.
    if is_admin_media_cover(c) and is_durable_media() and not is_ephemeral_media_url(c):
        return False
    if is_ephemeral_media_url(c):
        return True
    return False


def resolve_remote_cover_url(game: Game) -> str:
    """Best-effort Steam/Wikipedia CDN URL (no local download)."""
    from apps.catalog.management.commands.fetch_game_covers import (
        search_titles_for,
        steam_cover_url,
        wikipedia_cover_urls,
        http_get,
    )

    for query in search_titles_for(game):
        steam = steam_cover_url(query) or []
        if isinstance(steam, str):
            steam = [steam]
        for url in steam:
            try:
                data = http_get(url, timeout=20)
                if len(data) >= 2000:
                    return url
            except Exception:
                continue
            time.sleep(0.15)
        for url in wikipedia_cover_urls(query):
            try:
                data = http_get(url, timeout=20)
                if len(data) >= 1500:
                    return url
            except Exception:
                continue
            time.sleep(0.15)
        if steam or wikipedia_cover_urls(query):
            if steam:
                return steam[0]
    return ''


def repair_game_covers(
    *,
    limit: int = 500,
    force: bool = False,
    remote: bool = True,
    empty_only: bool = False,
    log=None,
) -> dict:
    """Fill empty / truly-dead covers. Never overwrite durable admin /media uploads."""
    emit = log or (lambda msg: logger.info(msg))
    covers_dir = _front_covers_dir()
    # When media storage is durable, default to empty-only unless force=True.
    if is_durable_media() and not force:
        empty_only = True

    qs = Game.objects.all().order_by('title')
    fixed_static = 0
    fixed_remote = 0
    skipped = 0
    failed = 0
    checked = 0
    preserved_media = 0

    for game in qs.iterator():
        if checked >= limit:
            break
        checked += 1

        if is_admin_media_cover(game.cover) and not is_ephemeral_media_url(game.cover):
            # Admin upload still reachable — leave it alone.
            preserved_media += 1
            skipped += 1
            continue

        if not force and not needs_cover_repair(game.cover, empty_only=empty_only):
            skipped += 1
            continue

        static = local_static_cover(game.id, covers_dir)
        if static:
            game.cover = static
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            fixed_static += 1
            emit(f'  ✓ {game.id} → {static}')
            continue

        if not remote:
            failed += 1
            continue

        try:
            url = resolve_remote_cover_url(game)
        except Exception as exc:
            emit(f'  ! {game.id}: {exc}')
            url = ''
        if url:
            game.cover = url[:500]
            close_old_connections()
            game.save(update_fields=['cover', 'updated_at'])
            fixed_remote += 1
            emit(f'  ✓ {game.id} → remote')
        else:
            failed += 1
            emit(f'  ! {game.id}: no cover source')
        time.sleep(0.35)

    return {
        'checked': checked,
        'fixed_static': fixed_static,
        'fixed_remote': fixed_remote,
        'skipped': skipped,
        'failed': failed,
        'preserved_media': preserved_media,
        'empty_only': empty_only,
        'durable_media': is_durable_media(),
        'covers_dir': str(covers_dir),
    }
