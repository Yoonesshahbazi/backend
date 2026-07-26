"""Download remote Telegram images into durable media storage."""

from __future__ import annotations

import logging
import uuid
from io import BytesIO

import requests
from django.core.files.uploadedfile import InMemoryUploadedFile

logger = logging.getLogger(__name__)

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
)


def persist_remote_image(url: str, *, folder: str = 'covers') -> str:
    """Mirror remote image via save_upload when durable media is available.

    Always returns a usable URL/path string (remote URL fallback when not durable).
    """
    src = (url or '').strip()
    if not src:
        return ''
    if not src.startswith(('http://', 'https://')):
        return src[:1000]

    try:
        from apps.common.media_service import is_durable_media, save_upload
    except Exception:
        return src[:1000]

    if not is_durable_media():
        return src[:1000]

    try:
        resp = requests.get(
            src,
            headers={
                'User-Agent': UA,
                'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
                'Referer': 'https://t.me/',
            },
            timeout=25,
        )
        resp.raise_for_status()
        ctype = (resp.headers.get('Content-Type') or 'image/jpeg').split(';')[0].strip()
        if 'image' not in ctype and not src.lower().endswith(
            ('.jpg', '.jpeg', '.png', '.webp', '.gif')
        ):
            return src[:1000]
        ext = {
            'image/jpeg': '.jpg',
            'image/jpg': '.jpg',
            'image/png': '.png',
            'image/webp': '.webp',
            'image/gif': '.gif',
        }.get(ctype, '.jpg')
        name = f'tg-{uuid.uuid4().hex[:10]}{ext}'
        bio = BytesIO(resp.content)
        upload = InMemoryUploadedFile(
            bio,
            field_name='file',
            name=name,
            content_type=ctype,
            size=len(resp.content),
            charset=None,
        )
        saved = save_upload(upload, folder=folder)
        path = (saved.get('path') or '').strip()
        if path.startswith('/media/'):
            return path[:1000]
        return (saved.get('url') or path or src)[:1000]
    except Exception:
        logger.exception('persist telegram image failed: %s', src[:120])
        return src[:1000]
