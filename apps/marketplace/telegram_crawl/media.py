"""Download remote Telegram images into durable media storage."""

from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def persist_remote_image(url: str, *, folder: str = 'covers', stem: str = 'tg') -> str:
    """Mirror remote image via save_remote_image (download + WebP compress).

    Always returns a usable URL/path string (remote URL fallback when not durable).
    """
    src = (url or '').strip()
    if not src:
        return ''
    if not src.startswith(('http://', 'https://')):
        return src[:1000]

    try:
        from apps.common.media_service import is_durable_media, save_remote_image
    except Exception:
        return src[:1000]

    if not is_durable_media():
        return src[:1000]

    referer = 'https://t.me/' if 't.me' in src or 'telesco.pe' in src else ''
    try:
        saved = save_remote_image(
            src,
            folder=folder,
            stem=stem,
            referer=referer,
        )
        path = (saved.get('path') or '').strip()
        if saved.get('ok') and path.startswith('/media/'):
            return path[:1000]
        return (saved.get('url') or path or src)[:1000]
    except Exception:
        logger.exception('persist telegram image failed: %s', src[:120])
        return src[:1000]
