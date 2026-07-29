"""Cover image middleware (crawl pipeline, not Django HTTP).

After a game is saved during telegram/web discovery, call
`after_game_persisted(game_id)`. The middleware resolves art in a hard order:

  1) نوع بازی / کنسول  → PS Store for PlayStation, Steam for Xbox
  2) نام بازی           → candidate art must be the same game
  3) فرانچایز / نسخه    → 2K25 ≠ 2K26, MW4 ≠ MW3, BO7 ≠ Cold War
  4) ادیشن              → base game ≠ trilogy / collection / DLC art
  5) کیفیت              → resolution, aspect, not a blank placeholder
  6) فشرده‌سازی          → WebP into durable media

Every stored cover records provenance in `GameCoverAsset`, so a later audit can
pass games whose art is already correct and only re-fetch the wrong ones.
"""
from __future__ import annotations

import logging
from datetime import timedelta
from typing import Any, Optional

from django.utils import timezone

from apps.catalog.image_pipeline import (
    CoverCandidate,
    cover_title_reason,
    prepare_cover,
)
from apps.catalog.models import CoverStatus, Game, GameCoverAsset
from apps.catalog.services_covers import (
    enqueue_game_cover_remote,
    is_admin_media_cover,
    is_good_catalog_cover,
    is_store_promo_cover,
)
from apps.common.media_service import is_durable_media, is_ephemeral_media_url

logger = logging.getLogger(__name__)


AUTO_RETRY_COOLDOWN_HOURS = 12.0


def needs_cover_resolve(
    game: Game,
    *,
    force: bool = False,
    cooldown_hours: float = AUTO_RETRY_COOLDOWN_HOURS,
) -> bool:
    """True when the crawl should re-run the cover pipeline for this game.

    Covers flagged wrong or low quality are repaired automatically, with a
    cooldown so a game with no usable art is not re-fetched every crawl tick.
    Hand-curated art (static /covers, durable admin uploads) is left alone.
    """
    if force:
        return True
    cover = (game.cover or '').strip()
    if is_store_promo_cover(cover) or not is_good_catalog_cover(cover):
        return True
    if (
        is_admin_media_cover(cover)
        and is_durable_media()
        and not is_ephemeral_media_url(cover)
        and not cover.startswith('/media/covers/')
    ):
        return False

    state = audit_cover(game)
    if state['status'] not in ('wrong', 'low_quality'):
        return False

    asset = getattr(game, 'cover_asset', None)
    last_try = getattr(asset, 'checked_at', None)
    if (
        asset is not None
        and asset.status == CoverStatus.REJECTED
        and last_try
        and timezone.now() - last_try < timedelta(hours=float(cooldown_hours))
    ):
        return False
    return True


def after_game_persisted(game_id: str, *, force: bool = False) -> bool:
    """Post-crawl hook: enqueue exact high-quality cover resolve if needed.

    Returns True if a background job was scheduled (or already in flight).
    """
    gid = (game_id or '').strip()
    if not gid:
        return False
    game = (
        Game.objects.filter(pk=gid).select_related('cover_asset').first()
    )
    if not game:
        logger.debug('cover middleware: game %s not found', gid)
        return False
    if not needs_cover_resolve(game, force=force):
        return False
    return enqueue_game_cover_remote(gid)


# ---------------------------------------------------------------- provenance


def _legacy_source_title(game_id: str) -> tuple[str, str]:
    """(source, title) recorded by the older JSON cover cache, if any."""
    try:
        from apps.catalog.services_cover_fetch import _cache_get
    except Exception:
        return '', ''
    row = _cache_get(game_id) or {}
    ps_name = str(row.get('ps_name') or '').strip()
    if ps_name:
        return 'ps_store', ps_name
    steam_name = str(row.get('steam_name') or '').strip()
    if steam_name:
        return 'steam', steam_name
    return '', ''


def record_cover_asset(
    game: Game,
    *,
    path: str,
    source: Optional[str] = None,
    source_title: Optional[str] = None,
    source_url: Optional[str] = None,
    status: str = CoverStatus.VERIFIED,
    reason: str = '',
    width: Optional[int] = None,
    height: Optional[int] = None,
    nbytes: Optional[int] = None,
    image_format: Optional[str] = None,
) -> GameCoverAsset:
    """Upsert provenance. Omitted fields keep their stored value.

    A failed repair must not erase what we know about the current art, or a
    cover known to be wrong would silently look verified on the next audit.
    """
    defaults: dict[str, Any] = {
        'path': (path or '')[:512],
        'status': status,
        'reason': (reason or '')[:255],
        'checked_at': timezone.now(),
    }
    optional = {
        'source': (source or '')[:32] if source is not None else None,
        'source_title': (source_title or '')[:255] if source_title is not None else None,
        'source_url': (source_url or '')[:800] if source_url is not None else None,
        'width': int(width) if width is not None else None,
        'height': int(height) if height is not None else None,
        'bytes': int(nbytes) if nbytes is not None else None,
        'image_format': (image_format or '')[:16] if image_format is not None else None,
    }
    defaults.update({k: v for k, v in optional.items() if v is not None})

    asset, _ = GameCoverAsset.objects.update_or_create(game=game, defaults=defaults)
    # Keep the in-memory relation fresh so a following audit sees new values.
    try:
        game.cover_asset = asset
    except Exception:
        pass
    return asset


def audit_cover(game: Game) -> dict[str, Any]:
    """Classify a game's current cover without touching it.

    status: missing | wrong | low_quality | verified | unverified
    Games whose art is already correct are reported as verified/unverified and
    must be passed over by the repair step.
    """
    cover = (game.cover or '').strip()
    asset = getattr(game, 'cover_asset', None)

    if not cover or is_store_promo_cover(cover):
        return {'status': 'missing', 'reason': 'empty_or_promo', 'cover': cover}

    source = getattr(asset, 'source', '') or ''
    source_title = getattr(asset, 'source_title', '') or ''
    if not source_title:
        source, source_title = _legacy_source_title(game.id)

    if source_title:
        reason = cover_title_reason(game.title or game.title_fa, source_title)
        if reason:
            return {
                'status': 'wrong',
                'reason': reason,
                'cover': cover,
                'source': source,
                'source_title': source_title,
            }

    if asset is not None and asset.width and asset.height:
        quality = assess_dimensions(asset.width, asset.height)
        if quality:
            return {
                'status': 'low_quality',
                'reason': quality,
                'cover': cover,
                'source': source,
                'source_title': source_title,
            }

    # "Verified" means this exact file was fetched and gated by the pipeline.
    # A legacy title guess can describe art the file no longer holds.
    fetched = bool(
        asset is not None
        and asset.path == cover
        and (asset.source_url or asset.source == 'inherit')
    )
    if source_title and fetched:
        return {
            'status': 'verified',
            'reason': '',
            'cover': cover,
            'source': source,
            'source_title': source_title,
        }
    return {
        'status': 'unverified',
        'reason': 'legacy_provenance' if source_title else 'no_provenance',
        'cover': cover,
        'source': source,
        'source_title': source_title,
    }


def scan_stored_cover_quality(game: Game) -> dict[str, Any]:
    """Read a stored /media cover and record its real dimensions (no rewrite).

    Gives dimension-less legacy covers a quality verdict without touching art.
    """
    from django.core.files.storage import default_storage

    from apps.catalog.image_pipeline import assess_image

    cover = (game.cover or '').strip()
    if not cover.startswith('/media/'):
        return {'ok': False, 'reason': 'not_media'}
    rel = cover[len('/media/'):].lstrip('/')
    try:
        with default_storage.open(rel, 'rb') as fh:
            data = fh.read()
    except Exception as exc:
        return {'ok': False, 'reason': str(exc)[:120]}

    assessment = assess_image(data)
    asset = getattr(game, 'cover_asset', None)
    record_cover_asset(
        game,
        path=cover,
        source=getattr(asset, 'source', '') or '',
        source_title=getattr(asset, 'source_title', '') or '',
        source_url=getattr(asset, 'source_url', '') or '',
        status=getattr(asset, 'status', CoverStatus.UNVERIFIED),
        reason=assessment.reason,
        width=assessment.width,
        height=assessment.height,
        nbytes=assessment.bytes,
        image_format=assessment.image_format,
    )
    return {
        'ok': assessment.ok,
        'reason': assessment.reason,
        'width': assessment.width,
        'height': assessment.height,
        'bytes': assessment.bytes,
    }


def assess_dimensions(width: int, height: int) -> str:
    """Reason string when stored dimensions fail the cover quality gate."""
    from apps.catalog.image_pipeline import (
        MAX_ASPECT,
        MIN_ASPECT,
        MIN_HEIGHT,
        MIN_WIDTH,
    )

    if not width or not height:
        return ''
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        return f'low_resolution {width}x{height}'
    aspect = width / height
    if aspect > MAX_ASPECT:
        return f'landscape_art aspect={aspect:.2f}'
    if aspect < MIN_ASPECT:
        return f'too_narrow aspect={aspect:.2f}'
    return ''


# ------------------------------------------------------------------ resolve


def _download(url: str, *, timeout: float = 25.0) -> bytes:
    import requests

    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
            'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
        ),
        'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
    }
    resp = requests.get(url, headers=headers, timeout=timeout)
    resp.raise_for_status()
    return resp.content


def candidate_reason(game: Game, candidate: CoverCandidate) -> Optional[str]:
    """Steps 1–4: console source, game name, franchise/version, edition."""
    from apps.catalog.image_pipeline import allowed_sources_for_console

    if candidate.source and candidate.source in ('ps_store', 'steam'):
        allowed = allowed_sources_for_console(game.console or 'playstation')
        if candidate.source not in allowed:
            return f'console_source {candidate.source}'
    return cover_title_reason(game.title or game.title_fa, candidate.source_title)


def store_cover_candidate(
    game: Game,
    candidate: CoverCandidate,
    *,
    save: bool = True,
) -> dict[str, Any]:
    """Validate → download → quality gate → WebP → persist + record provenance."""
    from apps.common.media_service import save_bytes_image

    reason = candidate_reason(game, candidate)
    if reason:
        return {'ok': False, 'reason': reason, 'stage': 'match'}

    try:
        raw = _download(candidate.url)
    except Exception as exc:
        return {'ok': False, 'reason': str(exc)[:120], 'stage': 'download'}

    data, assessment = prepare_cover(raw)
    if not data:
        return {'ok': False, 'reason': assessment.reason, 'stage': 'quality'}

    meta = assessment.meta or {}
    if not save:
        return {
            'ok': True,
            'path': '',
            'bytes': meta.get('bytes') or len(data),
            'width': meta.get('width') or assessment.width,
            'height': meta.get('height') or assessment.height,
            'stage': 'dry_run',
        }

    saved = save_bytes_image(
        data,
        folder='covers',
        stem=str(game.id or 'cover'),
        content_type='image/webp' if meta.get('compressed') else '',
    )
    path = (saved.get('path') or '').strip()
    if not saved.get('ok') or not path:
        return {
            'ok': False,
            'reason': saved.get('error') or 'store_failed',
            'stage': 'store',
        }

    game.cover = path[:500]
    game.save(update_fields=['cover', 'updated_at'])
    record_cover_asset(
        game,
        path=path,
        source=candidate.source,
        source_title=candidate.source_title,
        source_url=candidate.url,
        status=CoverStatus.VERIFIED,
        width=meta.get('width') or assessment.width,
        height=meta.get('height') or assessment.height,
        nbytes=meta.get('bytes') or len(data),
        image_format=meta.get('image_format') or assessment.image_format,
    )
    return {
        'ok': True,
        'path': path,
        'bytes': meta.get('bytes') or len(data),
        'width': meta.get('width') or assessment.width,
        'height': meta.get('height') or assessment.height,
        'source': candidate.source,
        'source_title': candidate.source_title,
        'stage': 'stored',
    }


def build_cover_candidates(
    game: Game,
    *,
    budget_seconds: float = 45.0,
) -> list[CoverCandidate]:
    """Console-aware store candidates, each carrying its matched store title.

    All URLs of a matched product are returned (portrait art first) so the
    quality gate can skip landscape headers instead of settling for them.
    """
    import time

    from apps.catalog.image_pipeline import allowed_sources_for_console
    from apps.catalog.management.commands.fetch_game_covers import search_titles_for
    from apps.catalog.services_cover_fetch import (
        BudgetExceeded,
        playstation_cover_sources,
        steam_cover_source_list,
        wikipedia_cover_sources,
    )

    budget = max(5.0, float(budget_seconds))
    deadline = time.monotonic() + budget
    # Reserve the tail of the budget so the Wikipedia fallback is always reached.
    store_deadline = deadline - min(12.0, budget / 3)
    titles = search_titles_for(game)
    out: list[CoverCandidate] = []
    seen: set[str] = set()

    def _lookup(source: str, title: str) -> list[tuple[str, list[str]]]:
        if source == 'ps_store':
            matched, urls = playstation_cover_sources(
                title, game_id=game.id, deadline=store_deadline
            )
            return [(matched, urls)] if urls else []
        if source == 'wikipedia':
            return wikipedia_cover_sources(title, deadline=deadline)
        return steam_cover_source_list(
            title, game_id=game.id, deadline=store_deadline
        )

    for source in allowed_sources_for_console(game.console or 'playstation'):
        limit = deadline if source == 'wikipedia' else store_deadline
        for title in titles:
            if time.monotonic() >= limit:
                break
            try:
                hits = _lookup(source, title)
            except BudgetExceeded:
                return out
            except Exception:
                continue
            if not hits:
                continue
            for matched, urls in hits:
                for url in urls:
                    if url in seen:
                        continue
                    seen.add(url)
                    out.append(
                        CoverCandidate(
                            url=url, source=source, source_title=matched or title
                        )
                    )
            break
    return out


def inherit_sibling_cover(game: Game, *, save: bool = True) -> dict[str, Any]:
    """Reuse a sibling edition's already-good art (version/edition gated)."""
    from apps.catalog.services_covers import lookup_inheritable_cover_with_title

    cover, donor_title = lookup_inheritable_cover_with_title(game)
    if not cover or cover == (game.cover or '').strip():
        return {'ok': False, 'reason': 'no_sibling', 'stage': 'inherit'}
    if cover.startswith('http'):
        return store_cover_candidate(
            game,
            CoverCandidate(url=cover, source='inherit', source_title=donor_title),
            save=save,
        )
    if not save:
        return {'ok': True, 'path': cover, 'stage': 'dry_run', 'source': 'inherit'}

    game.cover = cover[:500]
    game.save(update_fields=['cover', 'updated_at'])
    record_cover_asset(
        game,
        path=cover,
        source='inherit',
        source_title=donor_title,
        status=CoverStatus.VERIFIED,
    )
    return {
        'ok': True,
        'path': cover,
        'source': 'inherit',
        'source_title': donor_title,
        'stage': 'inherited',
    }


def resolve_and_store_cover(
    game: Game,
    *,
    force: bool = False,
    budget_seconds: float = 45.0,
    save: bool = True,
) -> dict[str, Any]:
    """Full middleware run for one game. Correct covers are passed over."""
    if not force:
        state = audit_cover(game)
        if state['status'] in ('verified', 'unverified'):
            return {'ok': True, 'skipped': state['status'], 'reason': state['reason']}

    last: dict[str, Any] = {}
    for candidate in build_cover_candidates(game, budget_seconds=budget_seconds):
        last = store_cover_candidate(game, candidate, save=save)
        if last.get('ok'):
            return last

    inherited = inherit_sibling_cover(game, save=save)
    if inherited.get('ok'):
        return inherited

    last = last or inherited
    record_cover_asset(
        game,
        path=(game.cover or ''),
        status=CoverStatus.REJECTED,
        reason=str(last.get('reason') or 'no_candidate')[:255],
    )
    return last
