"""Post-persist cover resolve middleware (crawl pipeline, not Django HTTP).

After a game is saved during telegram/web discovery, call
`after_game_persisted(game_id)` so exact high-quality covers are fetched
asynchronously without blocking crawl workers.
"""
from __future__ import annotations

import logging

from apps.catalog.models import Game
from apps.catalog.services_covers import (
    enqueue_game_cover_remote,
    is_admin_media_cover,
    is_good_catalog_cover,
    is_store_promo_cover,
)
from apps.common.media_service import is_durable_media, is_ephemeral_media_url

logger = logging.getLogger(__name__)


def needs_cover_resolve(game: Game, *, force: bool = False) -> bool:
    """True when we should enqueue a remote cover resolve for this game."""
    if force:
        return True
    cover = (game.cover or '').strip()
    if is_store_promo_cover(cover):
        return True
    if not is_good_catalog_cover(cover):
        return True
    # Durable admin uploads are source of truth — never overwrite.
    if (
        is_admin_media_cover(cover)
        and is_durable_media()
        and not is_ephemeral_media_url(cover)
    ):
        return False
    # Static /covers or already-good media: leave alone unless forced.
    return False


def after_game_persisted(game_id: str, *, force: bool = False) -> bool:
    """Post-crawl hook: enqueue exact high-quality cover resolve if needed.

    Returns True if a background job was scheduled (or already in flight).
    """
    gid = (game_id or '').strip()
    if not gid:
        return False
    game = (
        Game.objects.filter(pk=gid)
        .only('id', 'title', 'title_fa', 'console', 'cover')
        .first()
    )
    if not game:
        logger.debug('cover middleware: game %s not found', gid)
        return False
    if not needs_cover_resolve(game, force=force):
        return False
    return enqueue_game_cover_remote(gid)
