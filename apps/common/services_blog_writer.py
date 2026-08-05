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

import json
import logging
import re
from typing import Any

import requests

from apps.common.blog_game_match import CatalogHit, game_price_cta_html
from apps.common.blog_voice import _resolve_voice_base_url, is_llm_voice_configured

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

    import os

    api_key = (os.environ.get('BLOG_VOICE_API_KEY') or '').strip()
    base = _resolve_voice_base_url()
    model = (
        os.environ.get('BLOG_VOICE_MODEL')
        or os.environ.get('OPENAI_MODEL')
        or 'openai/gpt-5-mini'
    )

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
        resp.raise_for_status()
        content = (
            resp.json()
            .get('choices', [{}])[0]
            .get('message', {})
            .get('content', '')
        )
    except Exception as exc:
        logger.warning('blog writer failed: %s', exc)
        return {'ok': False, 'error': str(exc)[:300], 'title_fa': '', 'body_fa': ''}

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
    return lines[0][:400], '\n'.join(f'<p>{ln}</p>' if not ln.startswith('<') else ln for ln in lines[1:])
