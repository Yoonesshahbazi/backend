"""
Persistent media storage + light image optimization for Coremega.

Backends (pick via env):
  1) S3-compatible (AWS S3 / Cloudflare R2 / MinIO) when AWS_STORAGE_BUCKET_NAME is set
  2) Local/Volume filesystem — MEDIA_ROOT (default: /data/media if present, else ./media)

Optimization on upload (Pillow):
  - convert to WebP when helpful
  - downscale very large covers/banners
  → smaller payloads → faster page/image loads (often ~25–50% less bytes)
"""
from __future__ import annotations

import io
import logging
import uuid
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

logger = logging.getLogger(__name__)

ALLOWED_FOLDERS = frozenset({'covers', 'banners', 'stores', 'sponsors', 'blog', 'voice'})
ALLOWED_CONTENT = {
    'image/jpeg': '.jpg',
    'image/jpg': '.jpg',
    'image/png': '.png',
    'image/webp': '.webp',
    'image/gif': '.gif',
}
ALLOWED_AUDIO_CONTENT = {
    'audio/mpeg': '.mp3',
    'audio/mp3': '.mp3',
    'audio/mp4': '.m4a',
    'audio/x-m4a': '.m4a',
    'audio/aac': '.aac',
    'audio/x-aac': '.aac',
    'audio/ogg': '.ogg',
    'audio/opus': '.opus',
    'audio/wav': '.wav',
    'audio/x-wav': '.wav',
    'audio/wave': '.wav',
    'audio/webm': '.webm',
}
ALLOWED_AUDIO_EXT = frozenset({'.mp3', '.m4a', '.aac', '.ogg', '.oga', '.opus', '.wav', '.webm'})
ALLOWED_ZIP_CONTENT = frozenset({
    'application/zip',
    'application/x-zip',
    'application/x-zip-compressed',
    'application/octet-stream',
})
AUDIO_MAX_BYTES = 200 * 1024 * 1024
ZIP_MAX_FILES = 100
VOICE_URL_MAX_CHARS = 20000

# Soft caps — keeps LCP images small without looking soft on phone screens
MAX_EDGE = {
    'covers': 900,
    'banners': 1600,
    'sponsors': 1600,
    'stores': 256,
    'blog': 1200,
}
WEBP_QUALITY = 82
# Card/list tiles display ~400 CSS px — serve a narrower sibling for srcset.
BLOG_CARD_WIDTH = 800
BLOG_CARD_QUALITY = 72
BLOG_CARD_SUFFIX = '-800'
# Homepage game cards display ~180–240 CSS px (2–4 columns).
COVER_CARD_WIDTH = 400
COVER_CARD_QUALITY = 68
COVER_CARD_SUFFIX = '-400'


def storage_kind() -> str:
    backend = (getattr(settings, 'STORAGES', {}) or {}).get('default', {}).get('BACKEND', '')
    if 'S3' in backend or 's3' in backend.lower():
        return 's3'
    return 'filesystem'


def is_durable_media() -> bool:
    """True when uploads survive Railway redeploys (S3 or Volume at /data)."""
    if storage_kind() == 's3':
        return True
    root = Path(str(getattr(settings, 'MEDIA_ROOT', '') or ''))
    try:
        # Railway Volume is typically mounted at /data (subdir may be created on first upload).
        posix = root.as_posix()
        if posix.startswith('/data'):
            return Path('/data').exists() or root.exists() or root.parent.exists()
    except Exception:
        pass
    return False


def is_ephemeral_media_url(url: str) -> bool:
    """True when a /media URL is missing on disk (or storage is not durable).

    S3 URLs are left alone. Filesystem /media paths are checked — Railway
    redeploys often leave DB pointing at files that no longer exist (404).
    """
    u = (url or '').strip()
    if not u:
        return False
    path = ''
    if u.startswith('/media/'):
        path = u
    else:
        try:
            from urllib.parse import urlparse

            parsed = urlparse(u)
            if (parsed.path or '').startswith('/media/'):
                path = parsed.path
        except Exception:
            return False
    if not path:
        return False
    if storage_kind() == 's3':
        return False
    rel = path[len('/media/') :].lstrip('/')
    if not rel:
        return True
    try:
        full = Path(str(settings.MEDIA_ROOT)) / rel
        return not full.is_file()
    except Exception:
        return True


# Served by the storefront (Vercel), not the API — never prefix PUBLIC_API_ORIGIN.
SITE_STATIC_PREFIXES = ('/covers/', '/banners/', '/stores/')
_BROWSER_DEAD_MEDIA_HOST = ('arvanstorage.ir', 'arvancaas.ir')


def _browser_dead_media_host(host: str) -> bool:
    h = (host or '').lower()
    return any(h.endswith(dead) or f'.{dead}' in h or dead in h for dead in _BROWSER_DEAD_MEDIA_HOST)


def public_media_url(path: str, request=None) -> str:
    """Public media URL for the storefront.

    `/covers|/banners|/stores/...` stay relative (front static).
    `/media/...` stays relative so the browser uses Vercel `/media` → S3 proxy.
    Never send Iranian browsers to Arvan S3 or the API hostname (TLS timeouts).
    """
    if not path:
        return ''
    p = str(path).strip()
    if not p:
        return ''
    if p.startswith(('http://', 'https://', 'data:')):
        # Undo mistaken absolutizing of site-static assets onto the API host.
        try:
            from urllib.parse import urlparse

            parsed = urlparse(p)
            if parsed.path.startswith(SITE_STATIC_PREFIXES):
                return parsed.path
            if parsed.path.startswith('/media/') and _browser_dead_media_host(parsed.netloc):
                q = f'?{parsed.query}' if parsed.query else ''
                return f'{parsed.path}{q}'
        except Exception:
            pass
        return p
    if p.startswith('//'):
        return f'https:{p}'

    if not p.startswith('/'):
        if p.startswith(('covers/', 'banners/', 'stores/')):
            p = f'/{p}'
        else:
            p = f'{settings.MEDIA_URL.rstrip("/")}/{p}'

    # Front-static assets must stay relative so <img> loads from the site origin.
    if p.startswith(SITE_STATIC_PREFIXES):
        return p

    if p.startswith('/media/'):
        cdn = (getattr(settings, 'MEDIA_CDN_URL', '') or '').rstrip('/')
        if cdn and not _browser_dead_media_host(cdn):
            rel = p[len('/media/') :]
            return f'{cdn}/{rel}'
        # Relative: Vercel (and Partner) rewrite /media to the bucket server-side.
        return p

    return p


def _safe_stem(name: str) -> str:
    stem = Path(name or 'image').stem
    safe = ''.join(ch if ch.isalnum() or ch in '-_' else '-' for ch in stem)[:40].strip('-')
    return safe or 'image'


def blog_card_relative_key(relative: str) -> str:
    """`blog/cover-abc.webp` → `blog/cover-abc-800.webp` (no-op if already card)."""
    rel = (relative or '').lstrip('/')
    if rel.startswith('media/'):
        rel = rel[len('media/') :]
    path = Path(rel)
    if not rel:
        return rel
    if path.stem.endswith(BLOG_CARD_SUFFIX):
        return str(path.with_suffix('.webp')) if path.suffix.lower() != '.webp' else rel
    if path.suffix.lower() not in {'.webp', '.jpg', '.jpeg', '.png'}:
        return rel
    return str(path.with_name(f'{path.stem}{BLOG_CARD_SUFFIX}.webp'))


def cover_card_relative_key(relative: str) -> str:
    """`covers/ps-foo-abc.webp` → `covers/ps-foo-abc-400.webp`."""
    rel = (relative or '').lstrip('/')
    if rel.startswith('media/'):
        rel = rel[len('media/') :]
    path = Path(rel)
    if not rel:
        return rel
    if path.stem.endswith(COVER_CARD_SUFFIX):
        return str(path.with_suffix('.webp')) if path.suffix.lower() != '.webp' else rel
    if path.suffix.lower() not in {'.webp', '.jpg', '.jpeg', '.png'}:
        return rel
    return str(path.with_name(f'{path.stem}{COVER_CARD_SUFFIX}.webp'))


def write_blog_card_variant(
    source_relative: str,
    *,
    source_bytes: bytes | None = None,
) -> str:
    """Write a ~800w WebP sibling for a blog cover. Returns relative key or ''."""
    rel = (source_relative or '').lstrip('/')
    if rel.startswith('media/'):
        rel = rel[len('media/') :]
    if not rel.startswith('blog/'):
        return ''
    card_rel = blog_card_relative_key(rel)
    if not card_rel or card_rel == rel:
        return ''
    if default_storage.exists(card_rel):
        return card_rel

    raw = source_bytes
    if raw is None:
        try:
            with default_storage.open(rel, 'rb') as fh:
                raw = fh.read()
        except Exception as exc:
            logger.info('blog card variant open failed %s: %s', rel, exc)
            return ''
    if not raw:
        return ''

    try:
        from PIL import Image, ImageOps
    except ImportError:
        return ''

    try:
        img = Image.open(io.BytesIO(raw))
        img = ImageOps.exif_transpose(img)
        img.load()
    except Exception as exc:
        logger.info('blog card variant decode failed %s: %s', rel, exc)
        return ''

    if img.mode == 'P':
        img = img.convert('RGBA')
    elif img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGB')

    w, h = img.size
    if w > BLOG_CARD_WIDTH:
        ratio = BLOG_CARD_WIDTH / float(w)
        img = img.resize(
            (BLOG_CARD_WIDTH, max(1, int(round(h * ratio)))),
            Image.Resampling.LANCZOS,
        )

    buf = io.BytesIO()
    img.save(buf, format='WEBP', quality=BLOG_CARD_QUALITY, method=4)
    try:
        default_storage.save(card_rel, ContentFile(buf.getvalue(), name=Path(card_rel).name))
    except Exception as exc:
        logger.info('blog card variant save failed %s: %s', card_rel, exc)
        return ''
    return card_rel


def write_cover_card_variant(
    source_relative: str,
    *,
    source_bytes: bytes | None = None,
    overwrite: bool = False,
) -> str:
    """Write a ~400w WebP sibling for a game cover. Returns relative key or ''."""
    rel = (source_relative or '').lstrip('/')
    if rel.startswith('media/'):
        rel = rel[len('media/') :]
    if not rel.startswith('covers/'):
        return ''
    card_rel = cover_card_relative_key(rel)
    if not card_rel or card_rel == rel:
        return ''
    if default_storage.exists(card_rel) and not overwrite:
        return card_rel

    raw = source_bytes
    if raw is None:
        try:
            with default_storage.open(rel, 'rb') as fh:
                raw = fh.read()
        except Exception as exc:
            logger.info('cover card variant open failed %s: %s', rel, exc)
            return ''
    if not raw:
        return ''

    try:
        from PIL import Image, ImageOps
    except ImportError:
        return ''

    try:
        img = Image.open(io.BytesIO(raw))
        img = ImageOps.exif_transpose(img)
        img.load()
    except Exception as exc:
        logger.info('cover card variant decode failed %s: %s', rel, exc)
        return ''

    if img.mode == 'P':
        img = img.convert('RGBA')
    elif img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGB')

    w, h = img.size
    if w > COVER_CARD_WIDTH:
        ratio = COVER_CARD_WIDTH / float(w)
        img = img.resize(
            (COVER_CARD_WIDTH, max(1, int(round(h * ratio)))),
            Image.Resampling.LANCZOS,
        )

    buf = io.BytesIO()
    img.save(buf, format='WEBP', quality=COVER_CARD_QUALITY, method=6)
    out = buf.getvalue()
    try:
        if overwrite and default_storage.exists(card_rel):
            default_storage.delete(card_rel)
        default_storage.save(card_rel, ContentFile(out, name=Path(card_rel).name))
    except Exception as exc:
        logger.info('cover card variant save failed %s: %s', card_rel, exc)
        return ''
    # #region agent log
    try:
        import json
        import time

        with open(
            '/Users/asanbar/Documents/data analysis/.cursor/debug-5e4fa8.log',
            'a',
            encoding='utf-8',
        ) as _dbg:
            _dbg.write(
                json.dumps(
                    {
                        'sessionId': '5e4fa8',
                        'runId': 'cover-400',
                        'hypothesisId': 'A',
                        'location': 'media_service.py:write_cover_card_variant',
                        'message': 'wrote cover card variant',
                        'data': {
                            'src': rel,
                            'out': card_rel,
                            'src_bytes': len(raw),
                            'out_bytes': len(out),
                            'width': img.size[0],
                        },
                        'timestamp': int(time.time() * 1000),
                    }
                )
                + '\n'
            )
    except Exception:
        pass
    # #endregion
    return card_rel


def audio_extension(upload) -> str:
    """Return a safe audio suffix, or raise ValueError for non-voice files."""
    content_type = (getattr(upload, 'content_type', '') or '').lower().split(';')[0].strip()
    ext = ALLOWED_AUDIO_CONTENT.get(content_type)
    name_ext = Path(getattr(upload, 'name', '') or '').suffix.lower()
    if name_ext == '.oga':
        name_ext = '.ogg'
    if ext:
        return ext
    if name_ext in ALLOWED_AUDIO_EXT:
        return name_ext
    raise ValueError('فقط MP3 / M4A / AAC / OGG / WAV / WEBM یا ZIP مجاز است.')


def is_zip_upload(upload) -> bool:
    name_ext = Path(getattr(upload, 'name', '') or '').suffix.lower()
    content_type = (getattr(upload, 'content_type', '') or '').lower().split(';')[0].strip()
    return name_ext == '.zip' or content_type in {
        'application/zip',
        'application/x-zip',
        'application/x-zip-compressed',
    }


def _safe_zip_member_name(name: str) -> str:
    raw = (name or '').replace('\\', '/')
    if raw.startswith('/') or raw.startswith('../') or '/../' in raw or raw.endswith('/..'):
        raise ValueError('مسیر فایل داخل ZIP مجاز نیست.')
    leaf = Path(raw).name
    if not leaf or leaf in {'.', '..'}:
        raise ValueError('نام فایل داخل ZIP نامعتبر است.')
    return leaf


def _zip_audio_ext(name: str) -> str | None:
    ext = Path(name).suffix.lower()
    if ext == '.oga':
        ext = '.ogg'
    return ext if ext in ALLOWED_AUDIO_EXT else None


def _persist_voice_bytes(data: bytes, *, stem: str, ext: str, folder: str, request=None) -> dict:
    filename = f'{_safe_stem(stem)}-{uuid.uuid4().hex[:10]}{ext}'
    relative = f'{folder}/{filename}'
    if storage_kind() == 'filesystem':
        try:
            Path(str(settings.MEDIA_ROOT)).mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
    saved = default_storage.save(relative, ContentFile(data, name=filename))
    try:
        storage_url = default_storage.url(saved)
    except Exception:
        storage_url = ''
    media_path = f'/media/{saved.lstrip("/")}'
    if storage_kind() == 's3' and storage_url and str(storage_url).startswith(('http://', 'https://')):
        url = str(storage_url)
        path = media_path
    else:
        path = media_path
        url = public_media_url(media_path, request=request)
    return {
        'ok': True,
        'path': path if str(path).startswith('/') else path,
        'url': url,
        'durable': is_durable_media(),
        'storage': storage_kind(),
        'folder': folder,
        'name': Path(saved).name,
        'bytes': len(data),
        'card_path': '',
    }


def save_voice_zip(upload, folder: str = 'voice', request=None, *, max_bytes: int | None = None) -> dict:
    """Unpack allowed audio from a zip and persist each file."""
    import zipfile

    folder = (folder or 'voice').strip().lower()
    if folder != 'voice':
        raise ValueError('فایل ZIP فقط در پوشه voice ذخیره می‌شود.')
    limit = int(
        max_bytes
        if max_bytes is not None
        else getattr(settings, 'MEDIA_VOICE_UPLOAD_MAX_BYTES', AUDIO_MAX_BYTES)
    )
    size = getattr(upload, 'size', None)
    if size and size > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل ZIP حداکثر {mb} مگابایت است.')
    raw = upload.read()
    if not raw:
        raise ValueError('فایل ZIP خالی است.')
    if len(raw) > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل ZIP حداکثر {mb} مگابایت است.')
    bio = io.BytesIO(raw)
    if not zipfile.is_zipfile(bio):
        raise ValueError('فایل ZIP معتبر نیست.')
    bio.seek(0)
    saved_rows: list[dict] = []
    try:
        zf = zipfile.ZipFile(bio)
    except zipfile.BadZipFile as exc:
        raise ValueError('فایل ZIP معتبر نیست.') from exc
    with zf:
        infos = [
            info
            for info in zf.infolist()
            if not info.is_dir()
            and '__macosx' not in info.filename.lower()
            and not Path(info.filename).name.startswith('.')
        ]
        if len(infos) > ZIP_MAX_FILES:
            raise ValueError(f'داخل ZIP حداکثر {ZIP_MAX_FILES} فایل مجاز است.')
        for info in infos:
            ext = _zip_audio_ext(info.filename)
            if not ext:
                continue
            if info.file_size > limit:
                mb = max(1, round(limit / (1024 * 1024)))
                raise ValueError(f'حجم هر فایل داخل ZIP حداکثر {mb} مگابایت است.')
            leaf = _safe_zip_member_name(info.filename)
            data = zf.read(info)
            if not data:
                continue
            saved_rows.append(
                _persist_voice_bytes(
                    data, stem=Path(leaf).stem, ext=ext, folder=folder, request=request
                )
            )
    if not saved_rows:
        raise ValueError('داخل ZIP هیچ فایل صوتی مجازی پیدا نشد.')
    first = saved_rows[0]
    paths = [row['path'] for row in saved_rows]
    first['paths'] = paths
    first['path'] = '\n'.join(paths)
    first['url'] = first.get('url') or paths[0]
    first['name'] = first.get('name') or ''
    first['bytes'] = sum(row.get('bytes') or 0 for row in saved_rows)
    return first


def save_audio_upload(upload, folder: str = 'voice', request=None, *, max_bytes: int | None = None) -> dict:
    """Persist a voice file without image optimization."""
    folder = (folder or 'voice').strip().lower()
    if folder != 'voice':
        raise ValueError('فایل صوتی فقط در پوشه voice ذخیره می‌شود.')
    if is_zip_upload(upload):
        return save_voice_zip(upload, folder=folder, request=request, max_bytes=max_bytes)
    limit = int(
        max_bytes
        if max_bytes is not None
        else getattr(settings, 'MEDIA_VOICE_UPLOAD_MAX_BYTES', AUDIO_MAX_BYTES)
    )
    size = getattr(upload, 'size', None)
    if size and size > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل صوتی حداکثر {mb} مگابایت است.')
    ext = audio_extension(upload)
    raw = upload.read()
    if not raw:
        raise ValueError('فایل صوتی خالی است.')
    if len(raw) > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل صوتی حداکثر {mb} مگابایت است.')
    return _persist_voice_bytes(
        raw,
        stem=getattr(upload, 'name', 'voice'),
        ext=ext,
        folder=folder,
        request=request,
    )


def optimize_image(upload, folder: str = 'covers') -> tuple[ContentFile, str, str, int]:
    """
    Returns (content_file, ext, content_type, byte_size).
    Falls back to original bytes if Pillow unavailable or decode fails.
    """
    original_name = getattr(upload, 'name', 'image') or 'image'
    content_type = (getattr(upload, 'content_type', '') or '').lower().split(';')[0].strip()
    ext = ALLOWED_CONTENT.get(content_type)
    name_ext = Path(original_name).suffix.lower()
    if not ext:
        if name_ext in {'.jpg', '.jpeg', '.png', '.webp', '.gif'}:
            ext = '.jpg' if name_ext == '.jpeg' else name_ext
        else:
            raise ValueError('فقط JPG / PNG / WEBP / GIF مجاز است.')

    raw = upload.read()
    try:
        upload.seek(0)
    except Exception:
        pass

    try:
        from PIL import Image, ImageOps
    except ImportError:
        filename = f'{_safe_stem(original_name)}-{uuid.uuid4().hex[:10]}{ext}'
        return (
            ContentFile(raw, name=filename),
            ext,
            content_type or 'application/octet-stream',
            len(raw),
        )

    try:
        img = Image.open(io.BytesIO(raw))
        img = ImageOps.exif_transpose(img)
        img.load()
    except Exception:
        filename = f'{_safe_stem(original_name)}-{uuid.uuid4().hex[:10]}{ext}'
        return (
            ContentFile(raw, name=filename),
            ext,
            content_type or 'application/octet-stream',
            len(raw),
        )

    if (img.format or '').upper() == 'GIF' or ext == '.gif':
        filename = f'{_safe_stem(original_name)}-{uuid.uuid4().hex[:10]}.gif'
        return ContentFile(raw, name=filename), '.gif', 'image/gif', len(raw)

    max_edge = MAX_EDGE.get(folder, 1200)
    w, h = img.size
    if max(w, h) > max_edge:
        img.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)

    if img.mode == 'P':
        img = img.convert('RGBA')
    elif img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGB')

    buf = io.BytesIO()
    save_kwargs = {'format': 'WEBP', 'quality': WEBP_QUALITY, 'method': 4}
    img.save(buf, **save_kwargs)
    data = buf.getvalue()

    if len(data) >= len(raw) * 0.98 and ext in {'.jpg', '.jpeg', '.webp'}:
        filename = f'{_safe_stem(original_name)}-{uuid.uuid4().hex[:10]}{ext}'
        return (
            ContentFile(raw, name=filename),
            ext,
            content_type or 'image/jpeg',
            len(raw),
        )

    filename = f'{_safe_stem(original_name)}-{uuid.uuid4().hex[:10]}.webp'
    return ContentFile(data, name=filename), '.webp', 'image/webp', len(data)


def save_upload(
    upload,
    folder: str = 'covers',
    request=None,
    *,
    max_bytes: int | None = None,
) -> dict:
    """
    Optimize + persist upload. Returns dict with path, url, name, storage, bytes.
    """
    folder = (folder or 'covers').strip().lower()
    if folder not in ALLOWED_FOLDERS:
        folder = 'covers'
    if folder == 'voice':
        return save_audio_upload(upload, folder=folder, request=request, max_bytes=max_bytes)

    limit = int(
        max_bytes
        if max_bytes is not None
        else getattr(settings, 'MEDIA_UPLOAD_MAX_BYTES', 5 * 1024 * 1024)
    )
    size = getattr(upload, 'size', None)
    if size and size > limit:
        mb = max(1, round(limit / (1024 * 1024)))
        raise ValueError(f'حجم فایل حداکثر {mb} مگابایت است.')

    content, _ext, _ctype, nbytes = optimize_image(upload, folder=folder)
    relative = f'{folder}/{content.name}'
    if storage_kind() == 'filesystem':
        try:
            Path(str(settings.MEDIA_ROOT)).mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
    try:
        content.seek(0)
    except Exception:
        pass
    full_bytes = content.read()
    saved = default_storage.save(
        relative, ContentFile(full_bytes, name=Path(relative).name)
    )

    card_key = ''
    if folder == 'blog':
        card_key = write_blog_card_variant(saved, source_bytes=full_bytes)
    elif folder == 'covers':
        card_key = write_cover_card_variant(saved, source_bytes=full_bytes)

    try:
        storage_url = default_storage.url(saved)
    except Exception:
        storage_url = ''

    media_path = f'/media/{saved.lstrip("/")}'
    if storage_kind() == 's3' and storage_url and str(storage_url).startswith(('http://', 'https://')):
        url = str(storage_url)
        path = media_path  # keep relative key-style path for DB stability when possible
    else:
        path = media_path
        url = public_media_url(media_path, request=request)

    return {
        'ok': True,
        'path': path if str(path).startswith('/') else path,
        'url': url,
        'durable': is_durable_media(),
        'storage': storage_kind(),
        'folder': folder,
        'name': Path(saved).name,
        'bytes': nbytes,
        'card_path': f'/media/{card_key}' if card_key else '',
    }


def save_bytes_image(
    data: bytes,
    *,
    folder: str = 'covers',
    stem: str = 'img',
    content_type: str = '',
    request=None,
) -> dict:
    """Persist already-prepared image bytes (e.g. WebP from the cover pipeline).

    Skips re-encoding: callers that already compressed must not pay for it twice.
    """
    folder = (folder or 'covers').strip().lower()
    if folder not in ALLOWED_FOLDERS:
        folder = 'covers'
    if not data:
        return {'ok': False, 'error': 'empty_bytes', 'path': '', 'url': ''}

    ctype = (content_type or '').lower().strip()
    if ctype not in ALLOWED_CONTENT:
        ctype = 'image/webp' if data[:4] == b'RIFF' else 'image/jpeg'
    ext = ALLOWED_CONTENT.get(ctype, '.jpg')

    filename = f'{_safe_stem(stem)}-{uuid.uuid4().hex[:10]}{ext}'
    relative = f'{folder}/{filename}'
    if storage_kind() == 'filesystem':
        try:
            Path(str(settings.MEDIA_ROOT)).mkdir(parents=True, exist_ok=True)
        except Exception:
            pass
    try:
        saved = default_storage.save(relative, ContentFile(data, name=filename))
    except Exception as exc:
        logger.info('save_bytes_image failed %s: %s', relative, exc)
        return {'ok': False, 'error': str(exc)[:200], 'path': '', 'url': ''}

    if folder == 'covers':
        write_cover_card_variant(saved, source_bytes=data)

    media_path = f'/media/{saved.lstrip("/")}'
    return {
        'ok': True,
        'path': media_path,
        'url': public_media_url(media_path, request=request),
        'durable': is_durable_media(),
        'storage': storage_kind(),
        'folder': folder,
        'name': Path(saved).name,
        'bytes': len(data),
    }


def save_remote_image(
    url: str,
    *,
    folder: str = 'covers',
    stem: str = 'img',
    request=None,
    timeout: float = 25.0,
    referer: str = '',
) -> dict:
    """Download a remote image, compress (WebP), and store in durable media.

    Returns same shape as save_upload. On failure returns {'ok': False, 'error': ...}.
    Does not hotlink CDNs when durable media is available.
    """
    import requests
    from django.core.files.uploadedfile import InMemoryUploadedFile

    src = (url or '').strip()
    if not src.startswith(('http://', 'https://')):
        return {'ok': False, 'error': 'not_http_url', 'path': '', 'url': ''}

    folder = (folder or 'covers').strip().lower()
    if folder not in ALLOWED_FOLDERS:
        folder = 'covers'

    headers = {
        'User-Agent': (
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
            'AppleWebKit/537.36 (KHTML, like Gecko) '
            'Chrome/124.0.0.0 Safari/537.36'
        ),
        'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
    }
    if referer:
        headers['Referer'] = referer

    try:
        resp = requests.get(src, headers=headers, timeout=timeout)
        resp.raise_for_status()
    except Exception as exc:
        logger.info('save_remote_image fetch failed %s: %s', src[:100], exc)
        return {'ok': False, 'error': str(exc)[:200], 'path': '', 'url': ''}

    ctype = (resp.headers.get('Content-Type') or 'image/jpeg').split(';')[0].strip().lower()
    if 'image' not in ctype and not src.lower().endswith(
        ('.jpg', '.jpeg', '.png', '.webp', '.gif')
    ):
        return {'ok': False, 'error': 'not_image', 'path': '', 'url': ''}

    ext = ALLOWED_CONTENT.get(ctype, '.jpg')
    safe = _safe_stem(stem)
    name = f'{safe}-{uuid.uuid4().hex[:10]}{ext}'
    bio = io.BytesIO(resp.content)
    upload = InMemoryUploadedFile(
        bio,
        field_name='file',
        name=name,
        content_type=ctype if ctype in ALLOWED_CONTENT else 'image/jpeg',
        size=len(resp.content),
        charset=None,
    )
    try:
        return save_upload(upload, folder=folder, request=request)
    except Exception as exc:
        logger.info('save_remote_image persist failed %s: %s', src[:100], exc)
        return {'ok': False, 'error': str(exc)[:200], 'path': '', 'url': ''}


def materialize_cover_url(url: str, *, game_id: str = '') -> str:
    """Turn a remote cover URL into durable compressed /media path when possible.

    Leaves local /covers and existing durable /media paths untouched.
    Falls back to the original URL if download/compress is unavailable.
    """
    c = (url or '').strip()
    if not c:
        return ''
    # Already a front static asset or relative media path we can keep.
    if c.startswith('/covers/'):
        return c
    if c.startswith('/media/'):
        if is_durable_media() and not is_ephemeral_media_url(c):
            return c
        # Ephemeral / missing file — try nothing here; caller may replace.
        return c
    if not c.startswith(('http://', 'https://')):
        return c[:500]
    if not is_durable_media():
        return c[:500]

    stem = _safe_stem(game_id or 'cover')
    # Avoid mistaking Steam CDN referrer blocks; empty referer is fine.
    saved = save_remote_image(c, folder='covers', stem=stem)
    if saved.get('ok') and (saved.get('path') or '').startswith('/media/'):
        return str(saved['path'])[:500]
    return c[:500]
