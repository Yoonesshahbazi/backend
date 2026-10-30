"""
Coremega original blog drafts via Liara OpenAI-compatible chat API.

This is the next layer after crawl+enrich:
  1) Ingest news about catalog games (services_blog + blog_game_match)
  2) Optionally ask the model to write a *new* Coremega-branded piece
     (buying angle / capacity / price CTA) — not a translation of the source.

Env (same as blog voice):
  BLOG_VOICE_API_KEY
  BLOG_VOICE_BASE_URL  (Liara: https://ai.liara.ir/api/v1/<workspaceId>)
  BLOG_VOICE_MODEL
"""
from __future__ import annotations

import html
import json
import logging
import re
from typing import Any

import requests

from apps.common.blog_game_match import CatalogHit, game_price_cta_html
from apps.common.blog_voice import (
    _disable_llm,
    _is_liara_balance_error,
    _resolve_voice_base_url,
    _resolve_voice_model,
    _response_error_text,
    format_llm_user_error,
    is_llm_voice_configured,
    llm_circuit_reason,
)

logger = logging.getLogger(__name__)

_SYSTEM = """تو سردبیر فارسی Coremega هستی.
Coremega فروشگاه نیست؛ مقایسه‌گر قیمت اکانت قانونی پلی‌استیشن و ایکس‌باکس است.
مقاله را از صفر به نام کورمگا بنویس (کپی/ترجمهٔ خبر منبع ممنوع).
لحن: شفاف، مفید، گیمینگ، بدون اغراق تبلیغاتی.
ساختار HTML ساده با <p> و در صورت نیاز <h2>.
حتماً زاویهٔ خریدار داشته باش: ظرفیت اکانت، مقایسه قیمت، هشدار پیش‌خرید.
در پایان لینک مقایسه قیمت را به شکل متنی ذکر کن؛ CTA جداگانه بعداً اضافه می‌شود.
فقط HTML بدنه را برگردان، بدون markdown و بدون توضیح اضافه."""


def draft_original_article(
    *,
    topic: str,
    news_context: str = '',
    hit: CatalogHit | None = None,
    max_tokens: int = 1400,
) -> dict[str, Any]:
    """Call Liara chat completions and return {title_fa, body_fa, ok, error}."""
    if not is_llm_voice_configured():
        return {
            'ok': False,
            'error': 'BLOG_VOICE_API_KEY / base URL not configured',
            'title_fa': '',
            'body_fa': '',
        }
    if llm_circuit_reason():
        return {
            'ok': False,
            'error': format_llm_user_error(),
            'title_fa': '',
            'body_fa': '',
        }

    import os

    api_key = (os.environ.get('BLOG_VOICE_API_KEY') or '').strip()
    base = _resolve_voice_base_url()
    model = _resolve_voice_model()

    game_line = ''
    if hit:
        game_line = f'بازی کاتالوگ: {hit.title} (id={hit.game_id})\n'

    user = (
        f'موضوع: {topic}\n'
        f'{game_line}'
        f'زمینهٔ خبر روز (فقط الهام، کپی نکن):\n{(news_context or "")[:2500]}\n\n'
        'خروجی JSON با کلیدهای title_fa و body_fa (body_fa = HTML با تگ p/h2).'
    )

    try:
        resp = requests.post(
            f'{base}/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
            },
            json={
                'model': model,
                'temperature': 0.6,
                'max_tokens': max_tokens,
                'messages': [
                    {'role': 'system', 'content': _SYSTEM},
                    {'role': 'user', 'content': user},
                ],
            },
            timeout=90,
        )
    except Exception as exc:
        logger.warning('blog writer failed: %s', exc)
        return {
            'ok': False,
            'error': format_llm_user_error(str(exc)),
            'title_fa': '',
            'body_fa': '',
        }

    if resp.status_code >= 400:
        err = _response_error_text(resp)
        if _is_liara_balance_error(err) or resp.status_code in (402, 403):
            _disable_llm(err or f'HTTP {resp.status_code}')
        logger.warning('blog writer HTTP %s: %s', resp.status_code, err)
        return {
            'ok': False,
            'error': format_llm_user_error(err),
            'title_fa': '',
            'body_fa': '',
        }

    try:
        content = (
            resp.json()
            .get('choices', [{}])[0]
            .get('message', {})
            .get('content', '')
        )
    except Exception as exc:
        logger.warning('blog writer parse failed: %s', exc)
        return {
            'ok': False,
            'error': format_llm_user_error(str(exc)),
            'title_fa': '',
            'body_fa': '',
        }

    title_fa, body_fa = _parse_writer_payload(content)
    if hit and body_fa and f'/game/{hit.game_id}' not in body_fa:
        body_fa = f'{body_fa.rstrip()}\n{game_price_cta_html(hit)}\n'
    if not title_fa or not body_fa:
        return {
            'ok': False,
            'error': 'model returned empty title/body',
            'title_fa': title_fa,
            'body_fa': body_fa,
            'raw': content[:1000],
        }
    return {'ok': True, 'error': '', 'title_fa': title_fa, 'body_fa': body_fa}


def _parse_writer_payload(content: str) -> tuple[str, str]:
    raw = (content or '').strip()
    if not raw:
        return '', ''
    # Strip ```json fences if present
    raw = re.sub(r'^```(?:json)?\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)
    try:
        data = json.loads(raw)
        if isinstance(data, dict):
            return (
                str(data.get('title_fa') or '').strip()[:400],
                str(data.get('body_fa') or '').strip(),
            )
    except Exception:
        pass
    # Fallback: first line title, rest body
    lines = [ln.strip() for ln in raw.splitlines() if ln.strip()]
    if not lines:
        return '', ''
    return lines[0][:400], '\n'.join(
        f'<p>{ln}</p>' if not ln.startswith('<') else ln for ln in lines[1:]
    )


def normalize_writer_body(text: str) -> str:
    """Keep HTML as-is; wrap plain paragraphs for the voice/manual form."""
    raw = (text or '').strip()
    if not raw:
        return ''
    if re.search(r'</?(p|h2|ul|ol|div|section)\b', raw, re.I):
        return raw
    chunks = [c.strip() for c in re.split(r'\n\s*\n', raw) if c.strip()]
    if not chunks:
        return ''
    return '\n'.join(
        f'<p>{html.escape(c).replace(chr(10), "<br>")}</p>' for c in chunks
    )


def _unique_original_slug(base: str) -> str:
    from django.utils.text import slugify

    from apps.common.models import BlogPost

    root = slugify(base, allow_unicode=True)[:70] or 'coremega-post'
    candidate = root
    n = 2
    while BlogPost.objects.filter(slug=candidate).exists():
        candidate = f'{root}-{n}'
        n += 1
    return candidate


def publish_original_post(
    *,
    title_fa: str,
    body_fa: str,
    excerpt_fa: str = '',
    game_id: str = '',
    cover_image: str = '',
    voice_url: str = '',
    slug: str = '',
    is_published: bool = True,
) -> dict[str, Any]:
    """Persist a Coremega-original post (indexable, source under /original/)."""
    from django.utils import timezone

    from apps.common.blog_game_match import CatalogHit, game_price_cta_html
    from apps.common.models import BlogPost
    from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

    title = (title_fa or '').strip()
    body = normalize_writer_body(body_fa)
    if not title or not body:
        return {'ok': False, 'error': 'title_fa and body_fa are required', 'post': None}

    gid = (game_id or '').strip()
    if not gid:
        try:
            from apps.common.blog_game_match import match_catalog_game_from_parts

            hit = match_catalog_game_from_parts(title, body)
            if hit:
                gid = hit.game_id
        except Exception:
            pass
    if gid and f'/game/{gid}' not in body:
        # Resolve a display title if possible
        try:
            from apps.catalog.models import Game

            g = Game.objects.filter(id=gid).only('id', 'title', 'title_fa').first()
            label = (g.title_fa or g.title or gid) if g else gid
        except Exception:
            label = gid
        body = f'{body.rstrip()}\n{game_price_cta_html(CatalogHit(gid, label, gid))}\n'

    excerpt = (excerpt_fa or '').strip()
    if not excerpt:
        plain = re.sub(r'<[^>]+>', ' ', body)
        excerpt = re.sub(r'\s+', ' ', plain).strip()[:280]

    final_slug = (slug or '').strip() or _unique_original_slug(title)
    source_url = f'{ORIGINAL_SOURCE_PREFIX}{final_slug}'
    if BlogPost.objects.filter(source_url=source_url).exists():
        return {
            'ok': False,
            'error': f'post already exists: {final_slug}',
            'post': None,
        }

    post = BlogPost.objects.create(
        slug=final_slug,
        trusted_site=None,
        source_url=source_url,
        title=title[:400],
        title_fa=title[:400],
        excerpt=excerpt[:2000],
        excerpt_fa=excerpt[:2000],
        body='',
        body_fa=body,
        cover_image=(cover_image or '')[:1000],
        voice_url=(voice_url or '')[:20000],
        published_at=timezone.now(),
        is_published=bool(is_published),
        is_indexable=True,
        related_game_id=gid[:64],
        admin_edited=True,
    )
    return {
        'ok': True,
        'error': '',
        'post': {
            'slug': post.slug,
            'title_fa': post.title_fa,
            'source_url': post.source_url,
            'is_published': post.is_published,
            'is_indexable': post.is_indexable,
            'related_game_id': post.related_game_id,
            'voice_url': post.voice_url,
            'path': f'/blog/{post.slug}',
        },
    }
