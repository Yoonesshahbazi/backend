"""Gen Z gaming voice for crawled blog copy (Persian).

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
    (re.compile(r'گفتنی\s+است\s+که'), 'نکته اینه که'),
    (re.compile(r'لازم\s+به\s+یادآوری\s+است\s+که'), 'یادت باشه که'),
    (re.compile(r'در\s+صورتی\s+که'), 'اگه'),
    (re.compile(r'چنانچه'), 'اگه'),
    (re.compile(r'به\s+منظورِ?'), 'برای'),
    (re.compile(r'علاوه\s+بر\s+این'), 'ضمناً'),
    (re.compile(r'از\s+سوی\s+دیگر'), 'از اون طرف'),
    (re.compile(r'قابل\s+ذکر\s+است\s+که'), 'نکته اینه که'),
    (re.compile(r'شایان\s+ذکر\s+است\s+که'), 'نکته اینه که'),
    (re.compile(r'لازم\s+به\s+ذکر\s+است\s+که'), 'باید بدونید که'),
    (re.compile(r'لازم\s+به\s+توضیح\s+است\s+که'), 'خلاصه اینکه'),
    (re.compile(r'بر\s+اساس\s+گزارش'), 'طبق گزارش'),
    (re.compile(r'به\s+گزارش'), 'طبق گزارش'),
    (re.compile(r'طبق\s+اعلام'), 'به گفته'),
    (re.compile(r'انتشار\s+یافت'), 'منتشر شد'),
    (re.compile(r'عرضه\s+خواهد\s+شد'), 'می‌آد'),
    (re.compile(r'عرضه\s+می‌شود'), 'می‌آد'),
    (re.compile(r'در\s+دسترس\s+قرار\s+می‌گیرد'), 'می‌تونی گیرش بیاری'),
    (re.compile(r'کاربران'), 'گیمرها'),
    (re.compile(r'مخاطبان'), 'گیمرها'),
    (re.compile(r'علاقه‌مندان'), 'طرفدارها'),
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

_VOICE_SYSTEM = """تو دبیر ارشد فارسی بلاگ گیمینگ Coremega هستی.
مخاطب: گیمر ایرانی نسل Z (حدود ۱۶–۲۸ سال).

متن مبدأ ممکن است انگلیسی یا فارسی باشد. خروجی همیشه فارسی و باید مثل یک
مقالهٔ واقعی مجلهٔ گیمینگ باشد — نه پاسخ چت‌بات، نه بریف سئو، نه ترجمهٔ
لفظ‌به‌لفظ، نه کپشن شبکه اجتماعی و نه خبرگزاری خشک.

قواعد سخت:
- گویش دوستانه و نسل‌Z: محاوره‌ای، خودمونی، کوتاه و خواندنی؛ مثل حرف زدن
  با دوست گیمرت، نه لحن خبرگزاری یا مقالهٔ دانشگاهی. از «می‌شه / می‌کنه /
  اگه / دیگه / خلاصه» طبیعی استفاده کن
- بالغ بمان؛ اسلنگ اجباری/لوس («داغون»، «ترند خیلی خفن!!!»)، کلیک‌بیت،
  ایموجی و هشتگ ممنوع
- مخاطب را فقط جایی مستقیم خطاب کن که طبیعی باشد
- تیترها باید کوتاه باشند (ترجیحاً زیر ~۶۰ کاراکتر؛ حداکثر حدود ۷۰)
- با لید جذاب و مفید شروع کن؛ بعد پاراگراف‌های کوتاه (هر پاراگراف یک ایده)
- زمینه بده: چه اتفاقی افتاده، چرا برای گیمر مهم است، بعد جزئیات
- برای متن بلند فقط تیترهای میانیِ واقعاً مفید بنویس؛ تیتر میانی را در یک خط
  جدا با «## » شروع کن. HTML یا Markdown دیگری ننویس
- واقعیت‌ها (اسم بازی، تاریخ، عدد، پلتفرم، نقل‌قول، نام منبع) را دقیق نگه دار؛ هیچ واقعیتی اختراع نکن
- اسم‌های انگلیسی بازی/برند را درست بنویس؛ در تیتر جمله‌های انگلیسیِ بلند نگذار
- اگر منبع/نقل‌قول در متن هست حفظش کن؛ منبع را از تیتر ننویس
- اگر اطلاعات منبع کم است، متن را کوتاه نگه دار و برای پُرکردن مقاله چیزی نساز
- فقط متن نهایی را برگردان؛ بدون مقدمه، بدون «بازنویسی:»، بدون توضیح اضافه
"""

_KIND_HINTS = {
    'title': (
        'این تیتر است. خیلی کوتاه و گیرا (ترجیحاً زیر ۶۰ کاراکتر، حداکثر ~۷۰). '
        'دوستانه و نسل‌Z، یک ایده؛ بدون کلیک‌بیت، بدون علامت زیاد، بدون نام '
        'سایت منبع، بدون جملهٔ انگلیسی بلند. فقط همان یک خط تیتر را برگردان.'
    ),
    'excerpt': (
        'این لید/خلاصه است. حداکثر ۲ جملهٔ کوتاه، دوستانه و نسل‌Z که نکتهٔ '
        'اصلی را بگوید؛ نه خلاصهٔ اداری و نه کلیک‌بیت.'
    ),
    'body': (
        'این بدنهٔ مطلب است. لحن دوستانه و نسل‌Z، پاراگراف‌های کوتاه، لید '
        'جذاب، زمینهٔ مفید و تیترهای میانی با «## » فقط وقتی به خواندن کمک '
        'می‌کنند. دیوار متن نساز.'
    ),
}

_LLM_ARTIFACT_PREFIX = re.compile(
    r'^(?:'
    r'(?:sure|of course|here(?:\'s| is))[,!]?\s+'
    r'|(?:the\s+)?(?:rewritten|revised)\s+(?:version|text|article)\s*[:：\-–—]?\s*'
    r'|(?:بازنویسی(?:\s*شده)?|نسخهٔ?\s*بازنویسی(?:\s*شده)?|متن\s*بازنویسی(?:\s*شده)?|'
    r'نسخهٔ?\s*جدید|این\s*نسخه)\s*[:：\-–—]?\s*'
    r')',
    re.I,
)

_LLM_ARTIFACT_SUFFIX = re.compile(
    r'\n*(?:'
    r'امیدوارم[^\n]*|'
    r'اگر سوالی[^\n]*|'
    r'let me know[^\n]*|'
    r'hope (?:this|that) helps[^\n]*'
    r')\s*$',
    re.I,
)


def _apply_colloquial_map(text: str) -> str:
    out = text or ''
    for pat, repl in _COLLOQUIAL_REPLACEMENTS:
        out = pat.sub(repl, out)
    out = re.sub(r'\s{2,}', ' ', out)
    out = re.sub(r'\s+([.!?؟،,;؛:])', r'\1', out)
    return out.strip()


def strip_llm_artifacts(text: str) -> str:
    """Remove chat/prompt wrappers so output reads like article copy."""
    t = (text or '').strip()
    if not t:
        return ''
    fenced = re.match(r'^```(?:\w+)?\s*\n?(.*?)\n?```(?:\s|$)(.*)$', t, re.S)
    if fenced:
        t = (fenced.group(1) or '').strip()
        trailing = (fenced.group(2) or '').strip()
        if trailing:
            t = f'{t}\n{trailing}'.strip()
    else:
        t = re.sub(r'^```(?:\w+)?\s*', '', t)
        t = re.sub(r'\s*```\s*', '\n', t).strip()
    if '<' in t and '>' in t:
        t = re.sub(r'(?is)<script[^>]*>.*?</script>', ' ', t)
        t = re.sub(r'(?is)<style[^>]*>.*?</style>', ' ', t)
        t = re.sub(r'(?s)<[^>]+>', ' ', t)
        t = re.sub(r'[ \t]+\n', '\n', t)
        t = re.sub(r'[ \t]{2,}', ' ', t)
    # Prefix may sit on the first line only
    first, _, rest = t.partition('\n')
    first = _LLM_ARTIFACT_PREFIX.sub('', first).strip()
    t = f'{first}\n{rest}'.strip() if rest else first
    t = _LLM_ARTIFACT_SUFFIX.sub('', t).strip()
    if len(t) >= 2 and (
        (t[0] == '«' and t[-1] == '»')
        or (t[0] == '"' and t[-1] == '"')
        or (t[0] == "'" and t[-1] == "'")
    ):
        t = t[1:-1].strip()
    return t.strip()


def _punch_up_title(title: str) -> str:
    t = (title or '').strip()
    if not t:
        return ''
    t = strip_llm_artifacts(t)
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
    # Keep titles scannable on mobile / card grids.
    if len(t) > 70:
        cut = t[:67]
        sp = cut.rfind(' ')
        t = (cut[:sp] if sp > 40 else cut).rstrip('،, ') + '…'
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


def _voice_paragraph(text: str, *, is_lead: bool = False) -> str:
    p = _apply_colloquial_map(text)
    p = _shorten_sentences(p)
    if is_lead:
        p = re.sub(
            r'^(?:در\s+این\s+(?:خبر|گزارش|مقاله)[,،]?\s*)',
            '',
            p,
        )
        p = re.sub(
            r'^(?:طبق\s+این\s+(?:خبر|گزارش)[,،]?\s*)',
            '',
            p,
        )
    return p.strip()


def is_llm_voice_configured() -> bool:
    """Whether crawler can use the configured editorial language model."""
    return bool((os.environ.get('BLOG_VOICE_API_KEY') or '').strip())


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
        or 'openai/gpt-5-mini'
    )
    kind_hint = _KIND_HINTS.get(kind, 'متن خبر را بازنویسی کن.')
    try:
        resp = requests.post(
            f'{base}/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
            },
            json={
                'model': model,
                'temperature': 0.55,
                'messages': [
                    {'role': 'system', 'content': _VOICE_SYSTEM},
                    {
                        'role': 'user',
                        'content': (
                            f'{kind_hint}\n\n'
                            'متن مبدأ (واقعیت‌ها را حفظ کن، لحن را مقاله کن):\n'
                            f'---\n{text[:4500]}'
                        ),
                    },
                ],
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        content = (
            ((data.get('choices') or [{}])[0].get('message') or {}).get('content')
            or ''
        ).strip()
        cleaned = strip_llm_artifacts(content)
        return cleaned or None
    except Exception as exc:
        logger.warning('blog voice LLM failed: %s', exc)
        return None


def rewrite_fa_genz_ux(text: str, *, kind: Kind = 'body') -> str:
    """Rewrite Persian blog copy for Coremega Gen Z gaming voice.

    Prefer optional LLM; always fall back to colloquial map + shorter lines.
    Preserves paragraph breaks so ZoomG HTML stays short and readable.
    """
    raw = (text or '').strip()
    if not raw:
        return ''

    llm = _llm_rewrite(raw, kind=kind)
    raw = strip_llm_artifacts(llm or raw)

    if kind == 'title':
        return _punch_up_title(raw)

    if kind == 'excerpt':
        # Keep excerpt as one or two short sentences, not a wall of text.
        joined = ' '.join(p.strip() for p in re.split(r'\n+', raw) if p.strip())
        out = _voice_paragraph(joined, is_lead=True)
        return out.strip()

    paras = [p.strip() for p in re.split(r'\n+', raw) if p.strip()]
    if not paras:
        return ''

    voiced: list[str] = []
    for i, para in enumerate(paras):
        piece = _voice_paragraph(para, is_lead=(i == 0))
        if piece:
            voiced.append(piece)
    return '\n\n'.join(voiced).strip()
