"""Crawl trusted gaming news feeds and publish Persian blog posts."""
from __future__ import annotations

import logging
import re
import time
import uuid
from datetime import datetime, timezone as dt_timezone
from email.utils import parsedate_to_datetime
from html import unescape
from typing import Any
from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree as ET

import requests
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.common.models import BlogPost, TrustedSite

logger = logging.getLogger(__name__)

UA = (
    'Mozilla/5.0 (compatible; CoremegaBot/1.0; +https://coremega.ir) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)

DEFAULT_FEEDS = {
    'kotaku': 'https://news.google.com/rss/search?q=site:kotaku.com&hl=en-US&gl=US&ceid=US:en',
    'ign': 'https://www.ign.com/rss/articles/feed',
    'gamespot': 'https://www.gamespot.com/feeds/mashup/',
    'gamesradar': 'https://www.gamesradar.com/feeds.xml',
    # Eurogamer native RSS (also used when Admin seeds the trusted site).
    'eurogamer': 'https://www.eurogamer.net/feed',
}

NS = {
    'atom': 'http://www.w3.org/2005/Atom',
    'content': 'http://purl.org/rss/1.0/modules/content/',
    'media': 'http://search.yahoo.com/mrss/',
    'dc': 'http://purl.org/dc/elements/1.1/',
}


def _strip_html(html: str = '') -> str:
    text = re.sub(r'(?is)<script[^>]*>.*?</script>', ' ', html or '')
    text = re.sub(r'(?is)<style[^>]*>.*?</style>', ' ', text)
    text = re.sub(r'(?s)<[^>]+>', ' ', text)
    text = unescape(text)
    return re.sub(r'\s+', ' ', text).strip()


def _article_source_text(html: str = '') -> str:
    """Preserve source paragraphs/headings for the editorial rewrite model."""
    text = re.sub(r'(?is)<script[^>]*>.*?</script>', ' ', html or '')
    text = re.sub(r'(?is)<style[^>]*>.*?</style>', ' ', text)
    text = re.sub(r'(?is)<h[1-3][^>]*>', '\n\n## ', text)
    text = re.sub(r'(?is)</h[1-3]>', '\n\n', text)
    text = re.sub(r'(?is)<(?:p|div|section|article|blockquote)[^>]*>', '\n\n', text)
    text = re.sub(r'(?is)</(?:p|div|section|article|blockquote)>', '\n\n', text)
    text = re.sub(r'(?is)<br\s*/?>', '\n', text)
    text = re.sub(r'(?s)<[^>]+>', ' ', text)
    text = unescape(text)
    lines = [re.sub(r'[ \t]+', ' ', line).strip() for line in text.splitlines()]
    return '\n\n'.join(line for line in lines if line)


_FETCH_ERROR_MARKERS = (
    'error 500',
    'server error)!!',
    'that’s an error',
    "that's an error",
    'there was an error. please try again later',
    'that’s all we know',
    "that's all we know",
    '502 bad gateway',
    '503 service unavailable',
    'access denied',
    'just a moment',  # cloudflare challenge crumbs
)


def looks_like_fetch_error(text: str = '') -> bool:
    """True when scraped body is an interstitial / HTTP error page, not article copy."""
    low = re.sub(r'\s+', ' ', (text or '').lower()).strip()
    if not low:
        return False
    hits = sum(1 for m in _FETCH_ERROR_MARKERS if m in low)
    if hits >= 2:
        return True
    if 'error 500' in low or 'server error)!!' in low:
        return True
    # Ultra-short English error shells after failed article fetch
    if len(low) < 220 and ('error' in low and 'try again' in low):
        return True
    return False


_URDU_ONLY = re.compile(r'[\u0679\u0688\u0691\u06BA\u06BE\u06C1\u06D2]')  # ٹ ڈ ڑ ں ھ ہ ے


def is_low_quality_fa(text: str = '') -> bool:
    """Reject mixed-script / untranslated / error-page Persian copy."""
    raw = (text or '').strip()
    if not raw:
        return True
    if looks_like_fetch_error(raw):
        return True
    if _URDU_ONLY.search(raw):
        return True
    from apps.common.blog_voice import has_untranslated_english

    if has_untranslated_english(raw, kind='body'):
        return True
    return False


_CTA_BLOCK_RE = re.compile(r'(?is)<p[^>]*class="[^"]*blog-cta[^"]*"[^>]*>.*?</p>')
MIN_CRAWL_SOURCE_CHARS = 400
MIN_CRAWL_BODY_WORDS = 60


def is_google_news_url(url: str = '') -> bool:
    host = urlparse(url or '').netloc.lower()
    return 'news.google.com' in host


def crawled_body_plain(html: str = '') -> str:
    """Article text without the price CTA we append to every matched post."""
    return _strip_html(_CTA_BLOCK_RE.sub(' ', html or ''))


def is_thin_source_text(text: str = '', *, title: str = '') -> bool:
    """RSS title dumps (Google News / empty description) are not articles."""
    plain = _strip_html(text)
    if len(plain) < MIN_CRAWL_SOURCE_CHARS:
        return True
    t = _strip_html(title)
    if t and len(plain) <= len(t) + 80:
        return True
    return False


def is_thin_crawled_body(body_html: str = '', *, title: str = '') -> bool:
    """Headline restated as a single lead + CTA — not a readable article."""
    plain = crawled_body_plain(body_html)
    if len(plain.split()) < MIN_CRAWL_BODY_WORDS:
        return True
    t = _strip_html(title)
    if t and len(plain) <= len(t) + 40:
        return True
    return False


def _first_image(html: str = '', base: str = '') -> str:
    if not html:
        return ''
    m = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', html, re.I)
    if not m:
        return ''
    src = m.group(1).strip()
    if base and src.startswith('/'):
        return urljoin(base, src)
    return src


def translate_to_fa(text: str, *, max_chars: int = 4500) -> str:
    """Background translator — Google via deep-translator (free endpoint)."""
    raw = (text or '').strip()
    if not raw:
        return ''
    chunk = raw[:max_chars]
    try:
        from deep_translator import GoogleTranslator

        out = GoogleTranslator(source='auto', target='fa').translate(chunk)
        return (out or chunk).strip()
    except Exception as exc:
        logger.warning('translate failed: %s', exc)
        return chunk


def localize_blog_fa(
    text: str,
    *,
    kind: str = 'body',
    max_chars: int = 4500,
    already_fa: bool = False,
) -> str:
    """Translate/rewrite into Coremega's approved Persian editorial voice."""
    from apps.common.blog_voice import (
        has_untranslated_english,
        is_llm_voice_configured,
        leftover_english_ratio,
        rewrite_fa_genz_ux,
    )

    raw = (text or '').strip()
    if not raw:
        return ''
    kind_lit = kind if kind in ('title', 'body', 'excerpt') else 'body'

    # Prefer one-pass LLM from the original English when configured.
    # If the call fails or leaves English prose/quotes, fall back to Google
    # then an offline colloquial pass (never ship raw English).
    if not already_fa and is_llm_voice_configured():
        out = rewrite_fa_genz_ux(raw[:max_chars], kind=kind_lit)  # type: ignore[arg-type]
        if (
            out
            and leftover_english_ratio(out) < 0.22
            and not has_untranslated_english(out, kind=kind_lit)  # type: ignore[arg-type]
        ):
            return out
        fa = translate_to_fa(raw, max_chars=max_chars)
        return rewrite_fa_genz_ux(fa, kind=kind_lit, skip_llm=True)  # type: ignore[arg-type]

    fa = raw if already_fa else translate_to_fa(raw, max_chars=max_chars)
    return rewrite_fa_genz_ux(fa, kind=kind_lit)  # type: ignore[arg-type]


# Site names that must never remain inside titles (source goes to footer only).
_SOURCE_NAME_RE = re.compile(
    r'(?:'
    r'IGN|Kotaku|GameSpot|GamesRadar(?:\+)?|Polygon|Eurogamer|Rock\s*Paper\s*Shotgun|'
    r'آی[\s\-‌]*جی[\s\-‌]*ان|کوتاکو|گیم[\s\-‌]*اسپات|گیمزرادار|گیمز\s*رادار'
    r')',
    re.I,
)


def clean_title_of_source(title: str = '', site: TrustedSite | None = None) -> str:
    """Strip publisher / site name from headline — ZoomG-style clean titles."""
    t = unescape((title or '').strip())
    if not t:
        return ''
    extras = []
    if site is not None:
        extras.extend(
            [
                site.name or '',
                site.name_fa or '',
                site.id or '',
            ]
        )
    for name in extras:
        name = (name or '').strip()
        if len(name) < 2:
            continue
        t = re.sub(rf'(?i)\b{re.escape(name)}\b', ' ', t)

    t = _SOURCE_NAME_RE.sub(' ', t)
    # "Title | IGN" / "Title - Kotaku" / "Title — GameSpot"
    t = re.sub(r'\s*[\|\-–—:·]\s*$', '', t)
    t = re.sub(r'^[\|\-–—:·]\s*', '', t)
    t = re.sub(r'\s*[\|\-–—]\s*[\|\-–—]\s*', ' — ', t)
    t = re.sub(r'\s{2,}', ' ', t).strip(' -\u2013\u2014|·:')
    return t.strip()


def _split_paragraphs(text: str) -> list[str]:
    """Split voice-rewritten plain text into short ZoomG paragraphs.

    When the rewriter already used newlines, keep those breaks (short natural
    paras). Otherwise group sentences lightly — never rebuild newsroom walls.
    """
    raw = (text or '').strip()
    if not raw:
        return []
    # Prefer existing newlines from Gen Z rewrite; keep them short.
    if '\n' in raw:
        parts = [p.strip() for p in re.split(r'\n+', raw) if p.strip()]
        out: list[str] = []
        for p in parts:
            if len(p) > 420:
                while len(p) > 420:
                    cut = p.rfind(' ', 0, 420)
                    if cut < 120:
                        cut = 420
                    out.append(p[:cut].strip())
                    p = p[cut:].strip()
                if p:
                    out.append(p)
            else:
                out.append(p)
        return out

    parts = re.split(r'(?<=[.!?؟۔])\s+', raw)
    out = []
    buf = ''
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if len(buf) + len(p) < 160 and buf:
            buf = f'{buf} {p}'
            if len(buf) >= 100:
                out.append(buf)
                buf = ''
        else:
            if buf:
                out.append(buf)
            if len(p) > 420:
                while len(p) > 420:
                    cut = p.rfind(' ', 0, 420)
                    if cut < 120:
                        cut = 420
                    out.append(p[:cut].strip())
                    p = p[cut:].strip()
                buf = p
            else:
                buf = p
    if buf:
        out.append(buf)
    return [p for p in out if p]


def _escape_html(s: str) -> str:
    return (
        (s or '')
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
    )


_FA_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')
TWITTER_LINK_LABEL = 'پُست در ایکس'
_OLD_TWITTER_LINK_LABEL = 'پُست در توییتر'
_TWITTER_STATUS_RE = re.compile(
    r'https?://(?:www\.)?(?:twitter|x)\.com/[A-Za-z0-9_]+/status/[0-9\u06F0-\u06F9\u0660-\u0669]+'
    r'(?:\?[^\s<"\']*)?',
    re.I,
)


def ascii_url_digits(url: str) -> str:
    return (url or '').translate(_FA_DIGITS)


def twitter_post_anchor(url: str) -> str:
    href = _escape_html(ascii_url_digits((url or '').strip()))
    return (
        f'<a href="{href}" target="_blank" rel="noopener noreferrer">'
        f'{TWITTER_LINK_LABEL}</a>'
    )


def twitter_post_box(url: str) -> str:
    return f'<p class="blog-x-post">{twitter_post_anchor(url)}</p>'


def linkify_twitter_status_html(html: str) -> str:
    """Turn a bare Twitter/X status URL (often dumped as an H2) into a labeled white box."""
    text = (html or '').replace(_OLD_TWITTER_LINK_LABEL, TWITTER_LINK_LABEL)
    text = re.sub(
        r'<h2[^>]*>\s*(' + _TWITTER_STATUS_RE.pattern + r')\s*</h2>',
        lambda m: twitter_post_box(m.group(1)),
        text,
        flags=re.I,
    )
    text = re.sub(
        r'<p(?:\s+class="[^"]*")?\s*>(\s*<a href="https?://(?:www\.)?(?:twitter|x)\.com/[^"]+"[^>]*>'
        + re.escape(TWITTER_LINK_LABEL)
        + r'</a>\s*)</p>',
        r'<p class="blog-x-post">\1</p>',
        text,
        flags=re.I,
    )
    text = re.sub(
        r'<p>\s*(' + _TWITTER_STATUS_RE.pattern + r')\s*</p>',
        lambda m: twitter_post_box(m.group(1)),
        text,
        flags=re.I,
    )

    def repl(m: re.Match) -> str:
        start = m.start()
        prefix = text[max(0, start - 10) : start]
        if 'href="' in prefix or "href='" in prefix:
            return m.group(0)
        return twitter_post_anchor(m.group(0))

    return _TWITTER_STATUS_RE.sub(repl, text)


def format_zoomg_article(title_fa: str, body_fa: str) -> tuple[str, str, str]:
    """Build ZoomG-like lead + HTML body from Gen Z UX-written plain text.

    Returns (clean_title, excerpt/lead, body_html).
    """
    from apps.common.blog_voice import _polish_lead

    title = clean_title_of_source(title_fa)
    paras = _split_paragraphs(body_fa)
    if not paras:
        paras = [title] if title else ['']

    lead = _polish_lead(paras[0]) or paras[0]
    rest = paras[1:]

    # Mid-section headings every ~3 paragraphs (listicle / long news feel like ZoomG)
    chunks: list[str] = [f'<p class="blog-lead">{_escape_html(lead)}</p>']
    for i, p in enumerate(rest):
        if p.startswith('## '):
            heading = p[3:].strip()
            if heading:
                chunks.append(f'<h2 class="blog-h2">{_escape_html(heading)}</h2>')
            continue
        # Lightweight section break for longer pieces — never promote a URL to H2
        if (
            i > 0
            and i % 3 == 0
            and len(p) < 90
            and not p.endswith(('.', '!', '?', '۔', '؟'))
            and not p.startswith(('http://', 'https://'))
        ):
            chunks.append(f'<h2 class="blog-h2">{_escape_html(p)}</h2>')
        else:
            chunks.append(f'<p>{_escape_html(p)}</p>')

    body_html = linkify_twitter_status_html('\n'.join(chunks))
    excerpt = lead[:400]
    return title[:400], excerpt, body_html


_NEWS_SLUG_PREFIX = 'خبر-'
_LEADING_NEWS_RE = re.compile(r'^(?:خبر[-_]*)+')
_PS_GAME_PREFIX_RE = re.compile(r'^ps-', re.I)


def _crawl_game_token(game_id: str) -> str:
    raw = (game_id or '').strip().lower()
    raw = _PS_GAME_PREFIX_RE.sub('', raw)
    return slugify(raw, allow_unicode=False)[:48]


def _crawl_slug_root(title: str, *, game_id: str = '') -> str:
    """Persian Coremega crawl slug: خبر-{game}-{topic}, no hex suffix."""
    topic = slugify((title or '').strip(), allow_unicode=True)[:80] or 'post'
    topic = _LEADING_NEWS_RE.sub('', topic).strip('-') or 'post'
    game = _crawl_game_token(game_id)
    if game and game in topic:
        root = f'{_NEWS_SLUG_PREFIX}{topic}'
    elif game:
        root = f'{_NEWS_SLUG_PREFIX}{game}-{topic}'
    else:
        root = f'{_NEWS_SLUG_PREFIX}{topic}'
    return root[:220]


def _unique_slug(title: str, source_url: str = '', *, game_id: str = '') -> str:
    """Stable Persian slug for a new crawled post; -2/-3 on collision."""
    root = _crawl_slug_root(title, game_id=game_id)
    from apps.common.models import BlogPost

    candidate = root
    n = 2
    while BlogPost.objects.filter(slug=candidate).exists():
        candidate = f'{root[:200]}-{n}'
        n += 1
    return candidate


# RSS/og:image often points at a 300px thumb. Don't persist those as hero art.
MIN_COVER_EDGE = 640
_GS_SCALE_DIRS = (
    'scale_tiny',
    'scale_small',
    'scale_medium',
    'scale_large',
    'scale_super',
    'screen_kubrick',
)
# Landscape GTA 6 leak art already on durable media — used when a crawl thumb is unusable.
GTA6_LEAK_COVER = '/blog-media/gta6-leaks-lucia-jason.jpg'

# Article HTML from these hosts 403s on cloud IPs (Arvan / Railway). Skip the GET.
PAGE_COVER_SKIP_HOSTS = frozenset(
    {
        'gamespot.com',
        'ign.com',
        'eurogamer.net',
    }
)


def page_cover_host_blocked(page_url: str) -> bool:
    """True when fetching the article page for og:image is known to 403 from cloud."""
    host = (urlparse(page_url or '').netloc or '').lower()
    if host.startswith('www.'):
        host = host[4:]
    return host in PAGE_COVER_SKIP_HOSTS


def related_game_cover(post) -> str:
    """Catalog cover for a crawled post, if the related game has usable art."""
    gid = (getattr(post, 'related_game_id', None) or '').strip()
    if not gid:
        return ''
    from apps.catalog.models import Game
    from apps.common.media_service import is_ephemeral_media_url

    cover = (
        Game.objects.filter(pk=gid).values_list('cover', flat=True).first() or ''
    ).strip()
    if not cover or is_ephemeral_media_url(cover):
        return ''
    return cover[:1000]


def prefer_hires_cover_url(url: str = '') -> str:
    """Rewrite GameSpot/IGN thumbnail CDN paths to the original upload."""
    raw = (url or '').strip()
    if not raw:
        return ''
    out = raw
    for slug in _GS_SCALE_DIRS:
        needle = f'/{slug}/'
        if needle in out:
            return out.replace(needle, '/original/', 1)
    return out


def image_max_edge(raw: bytes) -> int:
    try:
        from io import BytesIO

        from PIL import Image

        im = Image.open(BytesIO(raw or b''))
        return max(im.size)
    except Exception:
        return 0


def extract_page_cover(page_url: str) -> str:
    """Pull og:image / twitter:image from an article page."""
    link = (page_url or '').strip()
    if not link.startswith(('http://', 'https://')):
        return ''
    if page_cover_host_blocked(link):
        return ''
    try:
        resp = requests.get(
            link,
            headers={
                'User-Agent': UA,
                'Accept': 'text/html,application/xhtml+xml',
            },
            timeout=20,
        )
        resp.raise_for_status()
        html = resp.text[:250_000]
    except Exception as exc:
        status = getattr(getattr(exc, 'response', None), 'status_code', None)
        if status in (401, 403, 404):
            logger.info('page cover fetch skipped %s: %s', link[:80], exc)
        else:
            logger.warning('page cover fetch failed %s: %s', link[:80], exc)
        return ''

    patterns = [
        r'<meta[^>]+property=["\']og:image(?::secure_url)?["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::secure_url)?["\']',
        r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)["\']',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
        r'<link[^>]+rel=["\']image_src["\'][^>]+href=["\']([^"\']+)["\']',
        r'"image"\s*:\s*"(https?://[^"]+)"',
        r'"thumbnailUrl"\s*:\s*"(https?://[^"]+)"',
        r'<img[^>]+(?:data-src|data-lazy-src)=["\'](https?://[^"\']+)["\']',
    ]
    for pat in patterns:
        m = re.search(pat, html, re.I)
        if not m:
            continue
        src = unescape(m.group(1).strip())
        if src.startswith('//'):
            src = 'https:' + src
        elif src.startswith('/'):
            src = urljoin(link, src)
        if src.startswith(('http://', 'https://')) and 'svg' not in src.lower():
            return prefer_hires_cover_url(src)[:1000]
    # last resort: first large-ish img
    img = _first_image(html, link)
    if img.startswith(('http://', 'https://')):
        return prefer_hires_cover_url(img)[:1000]
    return ''


def persist_remote_cover(url: str, *, request=None) -> str:
    """Optionally mirror remote cover into durable media; else keep CDN URL.

    Railway's local disk is ephemeral — persisting there causes 404 after redeploy.
    Only save when S3 or a /data Volume is configured.
    """
    from apps.common.media_service import is_durable_media, is_ephemeral_media_url

    src = prefer_hires_cover_url((url or '').strip())
    if not src:
        return ''
    if is_ephemeral_media_url(src):
        return ''
    if not src.startswith(('http://', 'https://')):
        return src

    if not is_durable_media():
        return src[:1000]

    try:
        from io import BytesIO

        from django.core.files.uploadedfile import InMemoryUploadedFile

        from apps.common.media_service import save_upload

        resp = requests.get(
            src,
            headers={
                'User-Agent': UA,
                'Accept': 'image/avif,image/webp,image/apng,image/*,*/*;q=0.8',
                'Referer': src,
            },
            timeout=25,
        )
        resp.raise_for_status()
        edge = image_max_edge(resp.content)
        if edge and edge < MIN_COVER_EDGE:
            logger.info('skip tiny cover edge=%s %s', edge, src[:120])
            return ''
        ctype = (resp.headers.get('Content-Type') or 'image/jpeg').split(';')[0].strip()
        if 'image' not in ctype and not src.lower().endswith(
            ('.jpg', '.jpeg', '.png', '.webp', '.gif')
        ):
            return src
        ext = {
            'image/jpeg': '.jpg',
            'image/jpg': '.jpg',
            'image/png': '.png',
            'image/webp': '.webp',
            'image/gif': '.gif',
        }.get(ctype, '.jpg')
        name = f'cover-{uuid.uuid4().hex[:10]}{ext}'
        bio = BytesIO(resp.content)
        upload = InMemoryUploadedFile(
            bio, field_name='file', name=name, content_type=ctype,
            size=len(resp.content), charset=None,
        )
        saved = save_upload(upload, folder='blog', request=request)
        # Prefer durable relative /media path when available
        path = (saved.get('path') or '').strip()
        if path.startswith('/media/'):
            return path[:1000]
        return (saved.get('url') or path or src)[:1000]
    except Exception as exc:
        logger.warning('persist cover failed %s: %s', src[:80], exc)
        return src[:1000]


def repair_blog_covers(
    *, limit: int = 200, preserve_media: bool = False, log=None
) -> dict[str, int]:
    """Replace empty / dead /media blog covers with live remote og:image URLs.

    When preserve_media=True (durable Volume/S3), existing /media uploads are kept.
    """
    from apps.common.media_service import is_durable_media, is_ephemeral_media_url

    if preserve_media or is_durable_media():
        preserve_media = True

    emit = log or (lambda msg: logger.info(msg))
    qs = list(BlogPost.objects.order_by('-crawled_at')[:limit])
    fixed = 0
    skipped = 0
    failed = 0
    for post in qs:
        current = (post.cover_image or '').strip()
        if preserve_media and current and '/media/' in current and not is_ephemeral_media_url(
            current
        ):
            skipped += 1
            continue
        needs = (not current) or is_ephemeral_media_url(current)
        if not needs:
            skipped += 1
            continue
        image = ''
        if post.source_url and not page_cover_host_blocked(post.source_url):
            image = extract_page_cover(post.source_url)
            time.sleep(0.25)
        if not image:
            image = related_game_cover(post)
        if image:
            image = persist_remote_cover(image) or image
        # Never keep a /media URL that is missing on disk
        if image and is_ephemeral_media_url(image):
            image = ''
        if image:
            post.cover_image = image[:1000]
            post.save(update_fields=['cover_image', 'updated_at'])
            fixed += 1
            emit(f'  ✓ cover {post.slug}')
            continue
        if current and is_ephemeral_media_url(current) and not preserve_media:
            post.cover_image = ''
            post.save(update_fields=['cover_image', 'updated_at'])
        failed += 1
        emit(f'  ! no cover for {post.slug}')
    return {
        'fixed': fixed,
        'skipped': skipped,
        'failed': failed,
        'checked': len(qs),
        'preserve_media': preserve_media,
    }


def ingest_item(
    site: TrustedSite,
    item: dict[str, Any],
    *,
    related_hit=None,
    require_catalog_match: bool = True,
) -> BlogPost | None:
    """Create a FA blog post from a feed item.

    When ``require_catalog_match`` is True (default crawl mode), items that do
    not mention a catalog game / franchise / version are skipped before the
    expensive translate+voice pass.
    """
    from apps.common.blog_game_match import (
        game_price_cta_html,
        is_off_topic_blog,
        match_catalog_game,
        should_index_matched_post,
    )

    link = (item.get('link') or '').strip()
    if not link:
        return None
    if is_google_news_url(link):
        logger.info('skip google-news wrapper (no article body) %s', link[:120])
        return None
    if BlogPost.objects.filter(source_url=link).exists():
        return None

    title_raw = clean_title_of_source((item.get('title') or '').strip(), site)
    summary = (item.get('summary') or '').strip()
    if is_off_topic_blog(title_raw, summary):
        logger.info('skip off-topic blog for %s', link[:120])
        return None
    hit = related_hit or match_catalog_game(title_raw)
    if require_catalog_match and hit is None:
        return None

    body_html = item.get('body_html') or ''
    body_text = _article_source_text(body_html)[:4500] or summary
    if looks_like_fetch_error(body_text) or looks_like_fetch_error(summary):
        logger.info('skip fetch-error body for %s', link[:120])
        return None
    if is_thin_source_text(body_text, title=title_raw):
        logger.info('skip thin RSS stub for %s', link[:120])
        return None
    image = (item.get('image') or '').strip()
    if image:
        image = persist_remote_cover(image)
    if not (image or '').strip() and hit and hit.game_id == 'ps-gta6':
        image = GTA6_LEAK_COVER

    title_fa = clean_title_of_source(
        localize_blog_fa(title_raw, kind='title', max_chars=400),
        site,
    )
    time.sleep(0.35)
    # Translate + Gen Z UX rewrite, then derive ZoomG lead from it
    body_plain_fa = localize_blog_fa(
        body_text or summary, kind='body', max_chars=4500
    )
    time.sleep(0.25)
    title_fa, excerpt_fa, body_structured = format_zoomg_article(
        title_fa or title_raw, body_plain_fa or summary
    )
    body_out = body_structured or body_plain_fa or excerpt_fa or title_fa
    if is_low_quality_fa(title_fa) or is_low_quality_fa(excerpt_fa) or is_low_quality_fa(
        re.sub(r'<[^>]+>', ' ', body_out or '')
    ):
        logger.info('skip low-quality FA for %s', link[:120])
        return None
    if hit:
        cta = game_price_cta_html(hit)
        if cta not in (body_out or ''):
            body_out = f'{(body_out or "").rstrip()}\n{cta}\n'
    if is_thin_crawled_body(body_out, title=title_fa or title_raw):
        logger.info('skip thin FA body for %s', link[:120])
        return None

    indexable = should_index_matched_post(
        body_html=body_out or '',
        cover_image=image or '',
        hit=hit,
    )

    post = BlogPost.objects.create(
        slug=_unique_slug(
            title_fa or title_raw,
            link,
            game_id=(hit.game_id if hit else ''),
        ),
        trusted_site=site,
        source_url=link,
        title=title_raw[:400],
        title_fa=(title_fa or title_raw)[:400],
        excerpt=(summary or '')[:2000],
        excerpt_fa=(excerpt_fa or '')[:2000],
        body=body_text,
        body_fa=body_out,
        cover_image=image[:1000],
        published_at=item.get('published') or timezone.now(),
        is_published=True,
        is_indexable=indexable,
        related_game_id=(hit.game_id if hit else '')[:64],
    )
    return post


def prune_crawled_blog_posts(*, keep: int = 28, log=None) -> int:
    """Unpublish old crawled news so /blog stays a short, fresh list.

    Original Coremega posts (SEO + writer) are never touched.
    """
    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

    emit = log or (lambda msg: logger.info(msg))
    crawled = (
        BlogPost.objects.exclude(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
        .filter(is_published=True)
        .order_by('-published_at', '-crawled_at')
    )
    keep_ids = list(crawled.values_list('pk', flat=True)[: max(1, int(keep))])
    extra = crawled.exclude(pk__in=keep_ids)
    n = extra.update(is_published=False)
    if n:
        emit(f'  prune: unpublished {n} old crawled posts (kept {len(keep_ids)})')
    return n


def unpublish_junk_crawled_posts(*, log=None) -> int:
    """Hide fetch-error / off-topic crawled posts already in the DB."""
    from django.db.models import Q

    from apps.common.blog_game_match import is_off_topic_blog, match_catalog_game
    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

    emit = log or (lambda msg: logger.info(msg))
    qs = BlogPost.objects.exclude(
        source_url__startswith=ORIGINAL_SOURCE_PREFIX
    ).filter(is_published=True)
    n = 0
    error_q = (
        Q(excerpt_fa__icontains='Error 500')
        | Q(body_fa__icontains='Error 500')
        | Q(excerpt_fa__icontains='Server Error')
        | Q(body_fa__icontains='Server Error')
    )
    n += qs.filter(error_q).update(is_published=False)
    leftover = []
    for post in qs.exclude(error_q).iterator():
        title = post.title or ''
        fa_blob = ' '.join(
            p for p in (post.title_fa, post.excerpt, post.excerpt_fa) if p
        )
        if is_off_topic_blog(title, fa_blob):
            leftover.append(post.pk)
        elif not (post.related_game_id or '').strip():
            leftover.append(post.pk)
        elif match_catalog_game(title) is None:
            leftover.append(post.pk)
        elif is_google_news_url(post.source_url):
            leftover.append(post.pk)
        elif is_thin_crawled_body(post.body_fa, title=post.title_fa or post.title):
            leftover.append(post.pk)
        elif is_low_quality_fa(post.title_fa or '') or is_low_quality_fa(
            post.excerpt_fa or post.body_fa or ''
        ):
            leftover.append(post.pk)
    if leftover:
        n += BlogPost.objects.filter(pk__in=leftover).update(is_published=False)
    emit(f'  junk: unpublished {n} crawled posts')
    return n


def unpublish_near_duplicate_crawled_posts(*, log=None) -> int:
    """Keep one crawled story per game when headlines are almost the same."""
    from difflib import SequenceMatcher

    from apps.common.blog_game_match import normalize_match_text
    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

    emit = log or (lambda msg: logger.info(msg))
    qs = (
        BlogPost.objects.exclude(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
        .filter(is_published=True)
        .order_by('-published_at', '-crawled_at')
    )
    kept: list[tuple[str, str]] = []
    drop: list[int] = []
    for post in qs.iterator():
        gid = (post.related_game_id or '').strip()
        hay = normalize_match_text(post.title or post.title_fa or '')
        if not hay:
            continue
        dup = False
        for kgid, khay in kept:
            if gid and gid == kgid and SequenceMatcher(None, hay, khay).ratio() >= 0.6:
                dup = True
                break
        if dup:
            drop.append(post.pk)
        else:
            kept.append((gid, hay))
    n = 0
    if drop:
        n = BlogPost.objects.filter(pk__in=drop).update(is_published=False)
    emit(f'  dupes: unpublished {n} near-duplicate crawled posts')
    return n


def public_blog_list_qs():
    """Published posts fit for the public /blog list (not junk crawl)."""
    from django.db.models import Q

    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX, SEO_CAMPAIGN_SLUGS

    return (
        BlogPost.objects.filter(is_published=True)
        .exclude(slug__in=SEO_CAMPAIGN_SLUGS)
        .filter(
            Q(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
            | Q(related_game_id__gt='')
        )
        .exclude(excerpt_fa__icontains='Error 500')
        .exclude(body_fa__icontains='Error 500')
        .select_related('trusted_site')
        .order_by('-published_at', '-crawled_at')
    )


def reformat_existing_posts(
    *,
    limit: int = 200,
    retranslate: bool = False,
    persist_covers: bool = True,
    published_only: bool = False,
    log=None,
) -> dict:
    """Re-voice crawled posts into Gen Z gaming Persian + ZoomG HTML.

    Original Coremega SEO pillar/campaign posts
    (`source_url` starting with ``https://coremega.ir/original/``) are never altered.
    When an English ``body`` exists, prefer translate+rewrite from that source
    (higher quality than re-voicing already-rewritten FA). ``retranslate=True``
    forces the English path even for short bodies.
    """
    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

    emit = log or (lambda msg: logger.info(msg))
    seo_excluded = BlogPost.objects.filter(
        source_url__startswith=ORIGINAL_SOURCE_PREFIX
    ).count()
    qs = BlogPost.objects.exclude(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
    if published_only:
        qs = qs.filter(is_published=True)
    qs = list(qs.select_related('trusted_site').order_by('-published_at', '-crawled_at')[:limit])
    updated = 0
    covers = 0
    for post in qs:
        site = post.trusted_site
        title_src = post.title or post.title_fa
        body_en = (post.body or '').strip()
        use_english = bool(body_en) and (retranslate or len(body_en) >= 60)
        if use_english:
            plain = localize_blog_fa(body_en[:4500], kind='body', max_chars=4500)
            time.sleep(0.3)
            title_fa = clean_title_of_source(
                localize_blog_fa(
                    clean_title_of_source(title_src, site),
                    kind='title',
                    max_chars=400,
                ),
                site,
            )
            time.sleep(0.2)
        else:
            # Strip HTML, then re-voice existing Persian
            plain = localize_blog_fa(
                _strip_html(post.body_fa) or post.excerpt_fa or body_en,
                kind='body',
                already_fa=True,
            )
            title_fa = clean_title_of_source(
                localize_blog_fa(
                    post.title_fa or title_src,
                    kind='title',
                    already_fa=True,
                ),
                site,
            )

        title_fa, excerpt_fa, body_html = format_zoomg_article(title_fa, plain)
        if is_low_quality_fa(title_fa) or is_low_quality_fa(excerpt_fa):
            emit(f'  · skip low-quality rewrite {post.slug}')
            continue
        post.title_fa = title_fa[:400]
        post.title = clean_title_of_source(post.title, site)[:400]
        post.excerpt_fa = excerpt_fa[:2000]
        post.body_fa = body_html
        fields = ['title', 'title_fa', 'excerpt_fa', 'body_fa', 'updated_at']
        from apps.common.media_service import is_ephemeral_media_url

        if persist_covers:
            cur = (post.cover_image or '').strip()
            if not cur or is_ephemeral_media_url(cur):
                fresh = extract_page_cover(post.source_url) if post.source_url else ''
                time.sleep(0.2)
                if fresh:
                    new_cover = persist_remote_cover(fresh) or fresh
                    if new_cover:
                        post.cover_image = new_cover[:1000]
                        fields.append('cover_image')
                        covers += 1
            elif cur.startswith(('http://', 'https://')):
                # Optional mirror when durable storage exists
                new_cover = persist_remote_cover(cur)
                if new_cover and new_cover != cur:
                    post.cover_image = new_cover[:1000]
                    fields.append('cover_image')
                    covers += 1
        post.save(update_fields=fields)
        updated += 1
        emit(f'  ✓ reformatted {post.slug}')
    return {
        'updated': updated,
        'covers_persisted': covers,
        'seo_excluded': seo_excluded,
    }


def _parse_date(value: str | None):
    if not value:
        return None
    try:
        dt = parsedate_to_datetime(value)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, dt_timezone.utc)
        return dt
    except Exception:
        pass
    try:
        # atom
        if value.endswith('Z'):
            value = value[:-1] + '+00:00'
        dt = datetime.fromisoformat(value)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, dt_timezone.utc)
        return dt
    except Exception:
        return None


def _text(el: ET.Element | None) -> str:
    if el is None:
        return ''
    return (el.text or '').strip()


def _find_text(parent: ET.Element, paths: list[str]) -> str:
    for path in paths:
        el = parent.find(path, NS) if ':' in path else parent.find(path)
        if el is None and ':' in path:
            # try without ns map using clark notation already in path
            el = parent.find(path)
        t = _text(el)
        if t:
            return t
        if el is not None and el.text is None:
            # nested html
            inner = ''.join(ET.tostring(c, encoding='unicode') for c in list(el))
            if inner.strip():
                return inner
    return ''


def _find_attr(parent: ET.Element, path: str, attr: str) -> str:
    el = parent.find(path, NS)
    if el is None:
        el = parent.find(path)
    if el is None:
        return ''
    return (el.attrib.get(attr) or '').strip()


def parse_feed(xml_bytes: bytes) -> list[dict[str, Any]]:
    root = ET.fromstring(xml_bytes)
    items: list[dict[str, Any]] = []
    tag = root.tag.lower()

    # RSS 2.0
    channels = root.findall('channel') or root.findall('{http://www.w3.org/2005/Atom}feed')
    if 'rss' in tag or root.find('channel') is not None:
        channel = root.find('channel')
        for item in channel.findall('item') if channel is not None else []:
            title = _find_text(item, ['title'])
            link = _find_text(item, ['link'])
            if not link:
                link = _find_attr(item, 'link', 'href')
            desc = _find_text(item, ['description', 'content:encoded', '{http://purl.org/rss/1.0/modules/content/}encoded'])
            content = _find_text(
                item,
                [
                    '{http://purl.org/rss/1.0/modules/content/}encoded',
                    'content:encoded',
                    'description',
                ],
            ) or desc
            pub = _find_text(item, ['pubDate', 'dc:date', '{http://purl.org/dc/elements/1.1/}date'])
            image = (
                _find_attr(item, '{http://search.yahoo.com/mrss/}content', 'url')
                or _find_attr(item, '{http://search.yahoo.com/mrss/}thumbnail', 'url')
                or _find_attr(item, 'enclosure', 'url')
                or _first_image(content or desc, link)
            )
            guid = _find_text(item, ['guid']) or link
            if title and link:
                items.append(
                    {
                        'title': unescape(title),
                        'link': link.strip(),
                        'summary': _strip_html(desc)[:600],
                        'body_html': content or desc,
                        'image': image,
                        'published': _parse_date(pub),
                        'guid': guid,
                    }
                )
        return items

    # Atom
    for entry in root.findall('{http://www.w3.org/2005/Atom}entry') or root.findall('entry'):
        title = _find_text(entry, ['{http://www.w3.org/2005/Atom}title', 'title'])
        link = ''
        for link_el in entry.findall('{http://www.w3.org/2005/Atom}link') or entry.findall('link'):
            href = (link_el.attrib.get('href') or '').strip()
            rel = (link_el.attrib.get('rel') or 'alternate').lower()
            if href and rel in ('alternate', ''):
                link = href
                break
            if not link and href:
                link = href
        summary = _find_text(
            entry,
            [
                '{http://www.w3.org/2005/Atom}summary',
                '{http://www.w3.org/2005/Atom}content',
                'summary',
                'content',
            ],
        )
        pub = _find_text(
            entry,
            [
                '{http://www.w3.org/2005/Atom}published',
                '{http://www.w3.org/2005/Atom}updated',
                'published',
                'updated',
            ],
        )
        image = _first_image(summary, link)
        if title and link:
            items.append(
                {
                    'title': unescape(title),
                    'link': link.strip(),
                    'summary': _strip_html(summary)[:600],
                    'body_html': summary,
                    'image': image,
                    'published': _parse_date(pub),
                    'guid': link,
                }
            )
    return items


def fetch_feed(url: str, timeout: int = 25) -> list[dict[str, Any]]:
    resp = requests.get(
        url,
        headers={'User-Agent': UA, 'Accept': 'application/rss+xml, application/xml, text/xml, */*'},
        timeout=timeout,
    )
    resp.raise_for_status()
    return parse_feed(resp.content)


def crawl_trusted_sites(
    *,
    site_id: str | None = None,
    per_site: int = 1,
    log=None,
) -> dict[str, Any]:
    """Fetch newest articles from active trusted sites and publish FA posts."""
    emit = log or (lambda msg: logger.info(msg))
    qs = TrustedSite.objects.filter(is_active=True).order_by('sort_order', 'id')
    if site_id:
        qs = qs.filter(id=site_id)

    from apps.common.seo_blog_posts import ensure_seo_blog_posts

    try:
        ensure_seo_blog_posts(log=emit)
    except Exception as exc:  # noqa: BLE001 — crawl must continue
        emit(f'  seo blog seed skipped: {exc}')

    created = 0
    skipped = 0
    errors: list[str] = []
    posts: list[str] = []

    for site in qs:
        feed = (site.feed_url or '').strip() or DEFAULT_FEEDS.get(site.id, '')
        if not feed:
            # last resort: Google News for the domain
            host = urlparse(site.url).netloc or site.id
            feed = f'https://news.google.com/rss/search?q=site:{host}&hl=en-US&gl=US&ceid=US:en'
        emit(f'→ {site.id}: {feed}')
        try:
            items = fetch_feed(feed)
        except Exception as exc:
            # Kotaku / Cloudflare: fall back to Google News
            fallback = DEFAULT_FEEDS.get(site.id) or (
                f'https://news.google.com/rss/search?q=site:{urlparse(site.url).netloc}&hl=en-US&gl=US&ceid=US:en'
            )
            if fallback != feed:
                emit(f'  ! feed failed ({exc}); fallback {fallback}')
                try:
                    items = fetch_feed(fallback)
                except Exception as exc2:
                    errors.append(f'{site.id}: {exc2}')
                    emit(f'  ✗ {site.id}: {exc2}')
                    continue
            else:
                errors.append(f'{site.id}: {exc}')
                emit(f'  ✗ {site.id}: {exc}')
                continue

        taken = 0
        from apps.common.blog_game_match import match_catalog_game_from_parts

        for item in items:
            if taken >= per_site:
                break
            # Prefer deep links to the site itself when Google News wraps them
            link = item.get('link') or ''
            if 'news.google.com' in link:
                # keep as-is; still unique
                pass
            title_peek = (item.get('title') or '').strip()
            summary_peek = (item.get('summary') or '').strip()
            from apps.common.blog_game_match import is_off_topic_blog

            if is_off_topic_blog(title_peek, summary_peek):
                skipped += 1
                emit(f'  · skip (off-topic): {title_peek[:70]}')
                continue
            hit = match_catalog_game_from_parts(title_peek, summary_peek)
            if hit is None:
                skipped += 1
                emit(f'  · skip (no catalog game): {title_peek[:70]}')
                continue
            try:
                with transaction.atomic():
                    post = ingest_item(
                        site,
                        item,
                        related_hit=hit,
                        require_catalog_match=True,
                    )
            except Exception as exc:
                errors.append(f'{site.id} item: {exc}')
                emit(f'  ! item error: {exc}')
                continue
            if post:
                created += 1
                taken += 1
                posts.append(post.slug)
                emit(f'  ✓ {post.slug} → {post.related_game_id or hit.game_id}')
            else:
                skipped += 1
        site.last_crawled_at = timezone.now()
        site.save(update_fields=['last_crawled_at', 'updated_at'])

    cover_repair = repair_blog_covers(limit=80, log=emit)
    junk = unpublish_junk_crawled_posts(log=emit)
    dupes = unpublish_near_duplicate_crawled_posts(log=emit)
    pruned = prune_crawled_blog_posts(keep=28, log=emit)
    return {
        'created': created,
        'skipped': skipped,
        'errors': errors,
        'posts': posts,
        'sites': qs.count(),
        'cover_repair': cover_repair,
        'junk': junk,
        'dupes': dupes,
        'pruned': pruned,
    }


def ensure_default_trusted_sites() -> int:
    defaults = [
        {
            'id': 'kotaku',
            'name': 'Kotaku',
            'name_fa': 'کوتاکو',
            'url': 'https://kotaku.com/',
            'feed_url': DEFAULT_FEEDS['kotaku'],
            'sort_order': 1,
        },
        {
            'id': 'ign',
            'name': 'IGN',
            'name_fa': 'آی‌جی‌ان',
            'url': 'https://www.ign.com/',
            'feed_url': DEFAULT_FEEDS['ign'],
            'sort_order': 2,
        },
        {
            'id': 'gamespot',
            'name': 'GameSpot',
            'name_fa': 'گیم‌اسپات',
            'url': 'https://www.gamespot.com/',
            'feed_url': DEFAULT_FEEDS['gamespot'],
            'sort_order': 3,
        },
        {
            'id': 'gamesradar',
            'name': 'GamesRadar',
            'name_fa': 'گیمزرادار',
            'url': 'https://www.gamesradar.com/',
            'feed_url': DEFAULT_FEEDS['gamesradar'],
            'sort_order': 4,
        },
        {
            'id': 'eurogamer',
            'name': 'Eurogamer',
            'name_fa': 'یوروگیمر',
            'url': 'https://www.eurogamer.net/',
            'feed_url': DEFAULT_FEEDS['eurogamer'],
            'sort_order': 5,
        },
    ]
    n = 0
    for row in defaults:
        _, created = TrustedSite.objects.update_or_create(
            id=row['id'],
            defaults={**{k: v for k, v in row.items() if k != 'id'}, 'is_active': True},
        )
        if created:
            n += 1
    return n
