"""Gen Z / UX-writing voice for crawled blog copy (Persian).

Pipeline: crawl → Google translate → rewrite_fa_genz_ux → ZoomG HTML.

Optional LLM (OpenAI-compatible) when BLOG_VOICE_API_KEY is set;
otherwise a deterministic colloquial pass keeps tone readable offline.
"""
from __future__ import annotations

import logging
import os
import re
from typing import Literal

import requests

logger = logging.getLogger(__name__)

Kind = Literal['title', 'body', 'excerpt']

# Formal / newsroom Persian → short, spoken gaming Persian (Gen Z friendly).
# Order matters: longer phrases first.
_COLLOQUIAL_REPLACEMENTS: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r'مورد\s+بررسی\s+قرار\s+گرفت'), 'چک شد'),
    (re.compile(r'مورد\s+توجه\s+قرار\s+گرفت'), 'توجه جلب کرد'),
    (re.compile(r'به\s+اطلاع\s+می‌رساند'), 'اعلام کرد'),
    (re.compile(r'خاطرنشان\s+کرد'), 'گفت'),
    (re.compile(r'اظهار\s+داشت'), 'گفت'),
    (re.compile(r'عنوان\s+کرد'), 'گفت'),
    (re.compile(r'در\s+صورتی\s+که'), 'اگه'),
    (re.compile(r'چنانچه'), 'اگه'),
    (re.compile(r'به\s+منظورِ?'), 'برای'),
    (re.compile(r'علاوه\s+بر\s+این'), 'راستی'),
    (re.compile(r'از\s+سوی\s+دیگر'), 'از اون طرف'),
    (re.compile(r'قابل\s+ذکر\s+است\s+که'), 'نکته اینه که'),
    (re.compile(r'شایان\s+ذکر\s+است\s+که'), 'نکته اینه که'),
    (re.compile(r'لازم\s+به\s+ذکر\s+است\s+که'), 'باید بدونید که'),
    (re.compile(r'لازم\s+به\s+توضیح\s+است\s+که'), 'خلاصه اینکه'),
    (re.compile(r'بر\s+اساس\s+گزارش'), 'طبق گزارش'),
    (re.compile(r'طبق\s+اعلام'), 'به گفته'),
    (re.compile(r'انتشار\s+یافت'), 'منتشر شد'),
    (re.compile(r'عرضه\s+خواهد\s+شد'), 'می‌آد'),
    (re.compile(r'عرضه\s+می‌شود'), 'می‌آد'),
    (re.compile(r'در\s+دسترس\s+قرار\s+می‌گیرد'), 'می‌تونی گیرش بیاری'),
    (re.compile(r'کاربران'), 'گیمرها'),
    (re.compile(r'مخاطبان'), 'گیمرها'),
    (re.compile(r'علاقه‌مندان'), 'فن‌ها'),
    (re.compile(r'عناوین\s+بازی'), 'بازی‌ها'),
    (re.compile(r'عنوان\s+بازی'), 'بازی'),
    (re.compile(r'پلتفرم‌ها'), 'کنسول‌ها و PC'),
    (re.compile(r'می‌باشد'), 'هست'),
    (re.compile(r'می‌باشند'), 'هستن'),
    (re.compile(r'می‌گردد'), 'می‌شه'),
    (re.compile(r'می‌گردند'), 'می‌شن'),
    (re.compile(r'خواهد\s+شد'), 'می‌شه'),
    (re.compile(r'خواهند\s+شد'), 'می‌شن'),
    (re.compile(r'نخواهد\s+شد'), 'نمی‌شه'),
    (re.compile(r'می‌نماید'), 'می‌کنه'),
    (re.compile(r'می‌نمایند'), 'می‌کنن'),
    (re.compile(r'نمود'), 'کرد'),
    (re.compile(r'نمودند'), 'کردن'),
    (re.compile(r'می‌شود'), 'می‌شه'),
    (re.compile(r'می‌شوند'), 'می‌شن'),
    (re.compile(r'نمی‌شود'), 'نمی‌شه'),
    (re.compile(r'\bوی\b'), 'اون'),
    (re.compile(r'\bایشان\b'), 'اون‌ها'),
    (re.compile(r'همچنین'), 'ضمناً'),
    (re.compile(r'بدین\s+ترتیب'), 'اینجوری'),
    (re.compile(r'از\s+این\s+رو'), 'برای همین'),
    (re.compile(r'از\s+این\s+جهت'), 'برای همین'),
    (re.compile(r'در\s+نهایت'), 'آخرش'),
    (re.compile(r'در\s+حال\s+حاضر'), 'الان'),
    (re.compile(r'هم\s+اکنون'), 'همین الان'),
    (re.compile(r'به\s+زودی'), 'به‌زودی'),
    (re.compile(r'می‌توانید'), 'می‌تونی'),
    (re.compile(r'نمی‌توانید'), 'نمی‌تونی'),
    (re.compile(r'می‌توانند'), 'می‌تونن'),
    (re.compile(r'نمی‌توانند'), 'نمی‌تونن'),
    (re.compile(r'می‌توان(?![ندیی])'), 'می‌شه'),
    (re.compile(r'خواهید\s+دید'), 'می‌بینی'),
    (re.compile(r'مشاهده\s+کنند'), 'ببینن'),
    (re.compile(r'مشاهده\s+کنید'), 'ببین'),
    (re.compile(r'توجه\s+کنید'), 'حواست باشه'),
    (re.compile(r'لطفاً?\s*'), ''),
]

_VOICE_SYSTEM = """تو نویسندهٔ UX writing بلاگ Coremega هستی.
پرسونای مخاطب: نسل Z گیمر ایرانی (حدود ۱۶–۲۸ سال) که می‌خواد خبر بازی رو سریع و خودمونی بفهمه.

قواعد:
- فارسی محاوره‌ای، کوتاه، شفاف؛ مستقیم با «تو» حرف بزن
- لحن رسمی خبرگزاری، کلمات سنگین اداری و ترجمه‌ماشینی رو حذف کن
- واقعیت‌های خبر (اسم بازی، تاریخ، عدد، پلتفرم، نقل‌قول) رو عوض نکن و دروغ نساز
- ایموجی نگذار؛ هشتگ نگذار؛ کلیک‌بیت ننویس
- اسلنگ اجباری و لوس («داغون»، «ترند خیلی خفن!!!») استفاده نکن
- جمله‌ها کوتاه؛ پاراگراف‌ها کوتاه؛ اول فایده/نکته، بعد جزئیات
- فقط متن بازنویسی‌شده را برگردان، بدون توضیح اضافه
"""


def _apply_colloquial_map(text: str) -> str:
    out = text or ''
    for pat, repl in _COLLOQUIAL_REPLACEMENTS:
        out = pat.sub(repl, out)
    out = re.sub(r'\s{2,}', ' ', out)
    out = re.sub(r'\s+([.!?؟،,;؛:])', r'\1', out)
    return out.strip()


def _punch_up_title(title: str) -> str:
    t = (title or '').strip()
    if not t:
        return ''
    t = _apply_colloquial_map(t)
    # Drop stiff news prefixes
    t = re.sub(
        r'^(?:خبر\s+جدید[:：]?\s*|گزارش[:：]?\s*|اختصاصی[:：]?\s*)',
        '',
        t,
        flags=re.I,
    )
    # Soften trailing formal dots / quotes
    t = t.strip(' «»"\'')
    if len(t) > 110:
        cut = t[:107]
        sp = cut.rfind(' ')
        t = (cut[:sp] if sp > 60 else cut).rstrip('،, ') + '…'
    return t


def _shorten_sentences(text: str, *, max_sentence: int = 160) -> str:
    """Split run-on translated sentences so mobile reading stays easy."""
    parts = re.split(r'(?<=[.!?؟۔])\s+', (text or '').strip())
    out: list[str] = []
    for p in parts:
        p = p.strip()
        if not p:
            continue
        if len(p) <= max_sentence:
            out.append(p)
            continue
        # Break on و / که / اما when long
        chunks = re.split(r'\s+(?:و|اما|ولی|که)\s+', p)
        buf = ''
        for c in chunks:
            c = c.strip()
            if not c:
                continue
            candidate = f'{buf} {c}'.strip() if buf else c
            if len(candidate) > max_sentence and buf:
                out.append(buf.rstrip('،,') + '.')
                buf = c
            else:
                buf = candidate
        if buf:
            if not re.search(r'[.!?؟۔]$', buf):
                buf += '.'
            out.append(buf)
    return ' '.join(out)


def _llm_rewrite(text: str, *, kind: Kind) -> str | None:
    api_key = (os.environ.get('BLOG_VOICE_API_KEY') or '').strip()
    if not api_key:
        return None
    base = (
        os.environ.get('BLOG_VOICE_BASE_URL')
        or os.environ.get('OPENAI_BASE_URL')
        or 'https://api.openai.com/v1'
    ).rstrip('/')
    model = (
        os.environ.get('BLOG_VOICE_MODEL')
        or os.environ.get('OPENAI_MODEL')
        or 'gpt-4o-mini'
    )
    kind_hint = {
        'title': 'این یک تیتر خبری است؛ کوتاه، گیرا و بدون کلیک‌بیت.',
        'excerpt': 'این لید/خلاصه است؛ حداکثر ۲ جمله خودمونی.',
        'body': 'این بدنهٔ خبر است؛ پاراگراف‌های کوتاه نگه دار.',
    }.get(kind, 'متن خبر را بازنویسی کن.')
    try:
        resp = requests.post(
            f'{base}/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
            },
            json={
                'model': model,
                'temperature': 0.45,
                'messages': [
                    {'role': 'system', 'content': _VOICE_SYSTEM},
                    {
                        'role': 'user',
                        'content': f'{kind_hint}\n\n---\n{text[:4500]}',
                    },
                ],
            },
            timeout=45,
        )
        resp.raise_for_status()
        data = resp.json()
        content = (
            ((data.get('choices') or [{}])[0].get('message') or {}).get('content')
            or ''
        ).strip()
        return content or None
    except Exception as exc:
        logger.warning('blog voice LLM failed: %s', exc)
        return None


def rewrite_fa_genz_ux(text: str, *, kind: Kind = 'body') -> str:
    """Rewrite Persian blog copy for Gen Z UX writing voice.

    Prefer optional LLM; always fall back to colloquial map + shorter lines.
    """
    raw = (text or '').strip()
    if not raw:
        return ''

    llm = _llm_rewrite(raw, kind=kind)
    if llm:
        raw = llm

    if kind == 'title':
        return _punch_up_title(raw)

    out = _apply_colloquial_map(raw)
    out = _shorten_sentences(out)
    # Soft opener for bodies: avoid stiff "در این خبر…"
    out = re.sub(
        r'^(?:در\s+این\s+(?:خبر|گزارش|مقاله)[,،]?\s*)',
        '',
        out,
    )
    return out.strip()
