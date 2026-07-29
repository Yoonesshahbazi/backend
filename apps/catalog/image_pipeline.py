"""Cover image pipeline: match → quality → WebP compression.

Hard order (mirrors the online crawl formula):
  1) نوع بازی / کنسول  → which store art is allowed (PS Store vs Steam)
  2) نام بازی           → candidate art title must be the same game
  3) فرانچایز / نسخه    → NBA 2K25 ≠ 2K26, MW4 ≠ MW3, BO7 ≠ Cold War
  4) ادیشن              → base game ≠ trilogy/collection/DLC/soundtrack art
  5) کیفیت              → min resolution, sane aspect, not a blank placeholder
  6) فشرده‌سازی          → WebP with a size cap

Everything here is pure (no DB, no network) so it is unit-testable offline.
"""
from __future__ import annotations

import io
import re
from dataclasses import dataclass, field
from typing import Any, Optional

# Cover art quality gates
MIN_EDGE = 200           # smaller than this looks blurry on cards
MIN_WIDTH = 200
MIN_HEIGHT = 260         # portrait box art; header strips fail this
MAX_ASPECT = 1.10        # width/height — above this is landscape banner art
MIN_ASPECT = 0.55
MIN_BYTES = 1500
BLANK_STDDEV = 3.0       # near-uniform image = placeholder

# Output encoding
COVER_MAX_EDGE = 900
COVER_WEBP_QUALITY = 82

# Multi-game packs — art must not cross between a pack and a single game
_PACK_RE = re.compile(
    r'\b(trilogy|collection|compilation|anthology|'
    r'double\s*pack|triple\s*pack|franchise\s*pack|\d\s*in\s*1)\b',
    re.I,
)
# "Cross-Gen / Family / Deluxe Bundle" is an edition of one game, not a pack
_SAFE_BUNDLE_RE = re.compile(
    r'\b(cross\s*-?\s*gen|family|deluxe|digital|standard|ultimate|premium)\s+bundle\b',
    re.I,
)
_BUNDLE_RE = re.compile(r'\bbundle\b', re.I)
# Store entries that are not the game itself (candidate-side reject)
_NON_GAME_RE = re.compile(
    r'\b(soundtrack|\bost\b|art\s*book|artbook|season\s*pass|expansion\s*pass|'
    r'dlc\s*pack|pro\s*pack|operator\s*pack|add\s*-?\s*on|demo|beta|trial|'
    r'toolkit|upgrade\s*pack)\b',
    re.I,
)
# Remaster/remake are different products from the original release
_REMASTER_RE = re.compile(r'\b(remaster(ed)?|remake|reloaded|resynced|redux)\b', re.I)


def _is_pack(title: str) -> bool:
    if _PACK_RE.search(title):
        return True
    return bool(_BUNDLE_RE.search(title)) and not _SAFE_BUNDLE_RE.search(title)


@dataclass
class CoverCandidate:
    """One possible cover image for a game."""

    url: str
    source: str = ''          # ps_store | steam | inherit | static | admin
    source_title: str = ''    # store-side title used for matching


@dataclass
class ImageAssessment:
    ok: bool
    reason: str = ''
    width: int = 0
    height: int = 0
    bytes: int = 0
    image_format: str = ''
    meta: dict[str, Any] = field(default_factory=dict)


def collection_mismatch(game_title: str, candidate_title: str) -> Optional[str]:
    """Reject art whose edition/scope differs from the catalog game."""
    g = game_title or ''
    c = candidate_title or ''
    if not g or not c:
        return None

    if _NON_GAME_RE.search(c) and not _NON_GAME_RE.search(g):
        return 'edition_non_game candidate'

    g_pack = _is_pack(g)
    c_pack = _is_pack(c)
    if c_pack and not g_pack:
        return 'edition_collection candidate_is_pack'
    if g_pack and not c_pack:
        return 'edition_collection game_is_pack'

    g_rem = bool(_REMASTER_RE.search(g))
    c_rem = bool(_REMASTER_RE.search(c))
    if g_rem != c_rem:
        return 'edition_remaster'

    return None


def cover_title_reason(game_title: str, candidate_title: str) -> Optional[str]:
    """None when candidate art may be used for this game, else a reason."""
    from apps.marketplace.scraper.matching import version_mismatch

    g = (game_title or '').strip()
    c = (candidate_title or '').strip()
    if not g or not c:
        return None
    reason = version_mismatch(g, c)
    if reason:
        return reason
    return collection_mismatch(g, c)


def cover_title_ok(game_title: str, candidate_title: str) -> bool:
    return cover_title_reason(game_title, candidate_title) is None


def allowed_sources_for_console(console: str) -> tuple[str, ...]:
    """Art sources for a console, most authoritative first.

    Wikipedia is last: it always has box art but at fair-use resolution.
    """
    if (console or '').lower() == 'xbox':
        return ('steam', 'ps_store', 'wikipedia')
    return ('ps_store', 'steam', 'wikipedia')


def _blankness(img) -> float:
    """Std-dev of a downscaled grayscale copy (0 = uniform placeholder)."""
    try:
        small = img.convert('L').resize((32, 32))
        pixels = list(small.getdata())
        n = len(pixels)
        if not n:
            return 0.0
        mean = sum(pixels) / n
        var = sum((p - mean) ** 2 for p in pixels) / n
        return var ** 0.5
    except Exception:
        return BLANK_STDDEV + 1  # cannot measure → do not reject on blankness


def assess_image(data: bytes) -> ImageAssessment:
    """Decode and quality-gate raw image bytes."""
    size = len(data or b'')
    if size < MIN_BYTES:
        return ImageAssessment(False, 'too_small_bytes', bytes=size)

    try:
        from PIL import Image
    except ImportError:
        return ImageAssessment(True, 'pillow_missing', bytes=size)

    try:
        img = Image.open(io.BytesIO(data))
        img.load()
    except Exception:
        return ImageAssessment(False, 'decode_failed', bytes=size)

    width, height = img.size
    fmt = (img.format or '').upper()
    if width < MIN_WIDTH or height < MIN_HEIGHT or min(width, height) < MIN_EDGE:
        return ImageAssessment(
            False, f'low_resolution {width}x{height}', width, height, size, fmt
        )

    aspect = width / height if height else 99.0
    if aspect > MAX_ASPECT:
        return ImageAssessment(
            False, f'landscape_art aspect={aspect:.2f}', width, height, size, fmt
        )
    if aspect < MIN_ASPECT:
        return ImageAssessment(
            False, f'too_narrow aspect={aspect:.2f}', width, height, size, fmt
        )

    if _blankness(img) < BLANK_STDDEV:
        return ImageAssessment(False, 'blank_placeholder', width, height, size, fmt)

    return ImageAssessment(True, '', width, height, size, fmt)


def compress_to_webp(
    data: bytes,
    *,
    max_edge: int = COVER_MAX_EDGE,
    quality: int = COVER_WEBP_QUALITY,
) -> tuple[bytes, dict[str, Any]]:
    """Downscale + encode WebP. Returns (bytes, meta); original on failure."""
    meta: dict[str, Any] = {
        'image_format': '',
        'width': 0,
        'height': 0,
        'bytes': len(data or b''),
        'compressed': False,
    }
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return data, meta

    try:
        img = Image.open(io.BytesIO(data))
        img = ImageOps.exif_transpose(img)
        img.load()
    except Exception:
        return data, meta

    if max(img.size) > max_edge:
        img.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)

    if img.mode == 'P':
        img = img.convert('RGBA')
    elif img.mode not in ('RGB', 'RGBA'):
        img = img.convert('RGB')

    buf = io.BytesIO()
    try:
        img.save(buf, format='WEBP', quality=quality, method=4)
    except Exception:
        return data, meta
    out = buf.getvalue()

    meta.update(
        {
            'image_format': 'WEBP',
            'width': img.size[0],
            'height': img.size[1],
            'bytes': len(out),
            'compressed': True,
            'source_bytes': len(data or b''),
        }
    )
    # Keep the original when WebP is not actually smaller.
    if len(out) >= len(data) and (data[:4] == b'RIFF'):
        meta['compressed'] = False
        meta['bytes'] = len(data)
        return data, meta
    return out, meta


def prepare_cover(data: bytes) -> tuple[bytes, ImageAssessment]:
    """Quality-gate then compress. Empty bytes when the image is rejected."""
    assessment = assess_image(data)
    if not assessment.ok:
        return b'', assessment
    out, meta = compress_to_webp(data)
    assessment.meta.update(meta)
    return out, assessment
