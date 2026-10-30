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
    (re.compile(r'نمی\s+شود'), 'نمی‌شه'),
    (re.compile(r'نمی\s+کنند'), 'نمی‌کنن'),
    (re.compile(r'نمی\s+کند'), 'نمی‌کنه'),
    (re.compile(r'بهینه\s*سازی'), 'بهینه‌سازی'),
    (re.compile(r'طبقه\s*بندی'), 'رده‌بندی'),
    (re.compile(r'لطفاً?\s*'), ''),
]

_VOICE_SYSTEM = """تو دبیر ارشد فارسی بلاگ گیمینگ Coremega هستی.
مخاطب: گیمر ایرانی نسل Z (حدود ۱۶–۲۸ سال).

متن مبدأ ممکن است انگلیسی یا فارسی باشد. خروجی همیشه ۱۰۰٪ فارسی خواندنی است
و باید مثل مقالهٔ واقعی مجلهٔ گیمینگ باشد — نه پاسخ چت‌بات، نه بریف سئو،
نه ترجمهٔ لفظ‌به‌لفظ، نه کپشن شبکه اجتماعی و نه خبرگزاری خشک.

قواعد سخت (اجباری):
- گویش دوستانه و نسل‌Z: محاوره‌ای، خودمونی، کوتاه و خواندنی؛ مثل حرف زدن
  با دوست گیمرت. از «می‌شه / می‌کنه / اگه / دیگه / خلاصه» طبیعی استفاده کن
- بالغ بمان؛ اسلنگ اجباری/لوس، کلیک‌بیت، ایموجی و هشتگ ممنوع
- مخاطب را فقط جایی مستقیم خطاب کن که طبیعی باشد
- تیتر: خیلی کوتاه و گیرا (هدف ۴۰–۵۵ کاراکتر؛ سقف سخت حدود ۶۰). یک ایده؛
  جملهٔ خبری بلند ممنوع
- لید جذاب و مفید؛ بعد پاراگراف‌های کوتاه (هر پاراگراف یک ایده)
- زمینه بده: چه شده، چرا برای گیمر مهم است، بعد جزئیات
- تیتر میانی فقط وقتی لازم است؛ در یک خط جدا با «## ». HTML/Markdown دیگر ننویس
- واقعیت‌ها (اسم بازی/برند، تاریخ، عدد، پلتفرم، نام منبع) را دقیق نگه دار؛
  هیچ واقعیتی اختراع نکن
- اسم بازی/برند/کنسول را لاتین درست بنویس (مثل GTA 6، PlayStation، Diablo 4)
- نقل‌قول و دیالوگ را کامل به فارسی معنی‌دار ترجمه کن و داخل «» بگذار؛
  جملهٔ انگلیسی نقل‌قول‌شده در خروجی ممنوع (حتی داخل گیومه)
- جمله‌های انگلیسی عادیِ متن مبدأ را هم کامل فارسی کن؛ تکه‌انگلیسی ممنوع
  (به‌جز اسم خاص بازی/برند/کنسول و مخفف‌های رایج مثل PC، PS5، RPG)
- نام سایت منبع (IGN و …) را در تیتر ننویس؛ در بدنه یک‌بار، طبیعی، در لید
- اگر اطلاعات کم است کوتاه بنویس؛ برای پُرکردن مقاله چیزی نساز
- لید حداکثر دو جمله
- فکت و ادعا را قاطی نکن. اگر هر دو در متن هست، بنویس «چی قطعیه: … چی شایعه است: …»
- این شعارها را ننویس: «این از مصاحبه است، نه از کلیپ لیک»، «لینک فایل لیک این‌جا نمی‌ذاریم»، «عدد تومان نمی‌سازیم»
- رویداد تاریخ‌دار را به وقت تهران بنویس
- عدد بازیکن و قیمت را با منبع و تاریخ دقیق نگه دار؛ طوری گرد نکن که ادعا عوض شود. قیمت تومان نساز
- فقط متن نهایی؛ بدون مقدمه، بدون «بازنویسی:»، بدون «عنوان:»/«لید:»/«بدنه:»
"""

_KIND_HINTS = {
    'title': (
        'این تیتر است. خیلی کوتاه (هدف ۴۰–۵۵ کاراکتر، حداکثر ۶۰). '
        'فارسی، دوستانه، سوم‌شخص، یک ایدهٔ کامل. '
        'با «من» شروع نکن؛ آخر تیتر را کامل ببند '
        '(بدون «یه»، بدون «پس»، بدون تکرار اسم بازی). '
        'بدون کلیک‌بیت، بدون منبع، بدون نقل‌قول انگلیسی، بدون جملهٔ بلند خبری. '
        'فقط یک خط تیتر.'
    ),
    'excerpt': (
        'این لید/خلاصه است. حداکثر ۲ جملهٔ کوتاه فارسی (نسل‌Z). '
        'نقل‌قول انگلیسی نگذار؛ همه را فارسی کن.'
    ),
    'body': (
        'این بدنهٔ مطلب است. ۱۰۰٪ فارسی خواندنی، لحن نسل‌Z، پاراگراف کوتاه. '
        'هر نقل‌قول/دیالوگ انگلیسی را به فارسی داخل «» ترجمه کن. '
        'جملهٔ انگلیسی باقی‌مانده ممنوع (به‌جز اسم بازی/برند). '
        'تیتر میانی با «## » فقط وقتی لازم است. '
        'فکت و ادعا را با «چی قطعیه» و «چی شایعه است» جدا کن. '
        'شعار سلب‌مسئولیت و قیمت تومان ننویس. رویداد تاریخ‌دار به وقت تهران.'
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

# Latin tokens that are OK to keep (games/brands/platforms), not full English prose.
_OK_LATIN_TOKEN = re.compile(
    r'^(?:'
    r'PC|PS[45]?|PSVR|Xbox|Switch|Steam|Epic|Nintendo|Sony|Microsoft|'
    r'PlayStation|GamePass|RPG|FPS|DLC|NPC|HP|GPU|CPU|VR|AR|AI|UI|UX|'
    r'IGN|Kotaku|GameSpot|Polygon|Eurogamer|'
    r'[A-Z]{2,8}|'  # GTA, RPG, DLC
    r'[A-Za-z]*\d[A-Za-z0-9]*|'  # PS5, 2K25, GTA6
    r'[A-Z][a-z]+(?:[A-Z][a-z0-9]+)+'  # PlayStation, GamePass, Pokémon-ish
    r')$',
)

_ENGLISH_QUOTE = re.compile(
    r'[«"\']\s*[A-Za-z][^»"\']{12,}[»"\']'
)
_ENGLISH_SENTENCE = re.compile(
    r'(?:^|[.!?؟\n]\s*)([A-Z][A-Za-z0-9 ,;:\'\-]{24,}[.!?])'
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
    # Drop structural labels some models echo (عنوان:/لید:/بدنه:)
    t = re.sub(
        r'(?m)^\s*(?:عنوان|تیتر|لید|خلاصه|بدنه|متن)\s*[:：]\s*',
        '',
        t,
    )
    t = re.sub(
        r'(?m)\s+(?:عنوان|تیتر|لید|خلاصه|بدنه|متن)\s*[:：]\s*',
        '\n\n',
        t,
    )
    t = _LLM_ARTIFACT_SUFFIX.sub('', t).strip()
    if len(t) >= 2 and (
        (t[0] == '«' and t[-1] == '»')
        or (t[0] == '"' and t[-1] == '"')
        or (t[0] == "'" and t[-1] == "'")
    ):
        t = t[1:-1].strip()
    return t.strip()


def _strip_ok_latin_tokens(text: str) -> str:
    """Remove brand/game Latin tokens so leftover ratio reflects prose only."""
    src = text or ''
    persian_letters = len(re.findall(r'[\u0600-\u06FF]', src))
    latin_letters = len(re.findall(r'[A-Za-z]', src))
    persian_heavy = persian_letters > 0 and (
        persian_letters / max(1, persian_letters + latin_letters) >= 0.55
    )

    def repl(m: re.Match[str]) -> str:
        tok = m.group(0)
        if _OK_LATIN_TOKEN.match(tok):
            return ' '
        # In mostly-Persian copy, short Title Case names (Diablo, Niantic) are OK.
        if persian_heavy and re.fullmatch(r'[A-Z][a-z]{1,18}', tok):
            return ' '
        return tok

    return re.sub(r"[A-Za-z][A-Za-z0-9:+\-']*", repl, src)


def leftover_english_ratio(text: str) -> float:
    """Share of Latin letters among letters; high ⇒ still mostly English."""
    # Ignore game/brand tokens so "PlayStation" + "GTA 6" don't trip FA copy.
    scrubbed = _strip_ok_latin_tokens(text or '')
    letters = re.findall(r'[A-Za-z\u0600-\u06FF]', scrubbed)
    if not letters:
        return 0.0
    latin = sum(1 for ch in letters if ('A' <= ch <= 'Z') or ('a' <= ch <= 'z'))
    return latin / len(letters)


def has_untranslated_english(text: str, *, kind: Kind = 'body') -> bool:
    """True when output still has English prose/quotes (not just game names)."""
    t = (text or '').strip()
    if not t:
        return False
    if _ENGLISH_QUOTE.search(t):
        return True
    if kind == 'title':
        # Titles may keep a short game name; reject long English clauses.
        if leftover_english_ratio(t) > 0.45 and len(
            re.findall(r'[A-Za-z]{3,}', _strip_ok_latin_tokens(t))
        ) >= 3:
            return True
        return False
    if leftover_english_ratio(t) >= 0.28:
        return True
    if _ENGLISH_SENTENCE.search(t):
        # Allow if the "sentence" is mostly known proper-noun tokens
        for m in _ENGLISH_SENTENCE.finditer(t):
            chunk = m.group(1)
            tokens = re.findall(r"[A-Za-z][A-Za-z0-9:+\-']*", chunk)
            if not tokens:
                continue
            ok = sum(1 for tok in tokens if _OK_LATIN_TOKEN.match(tok))
            if ok < max(1, int(0.7 * len(tokens))):
                return True
    return False


_TITLE_TAIL_FILLER = re.compile(
    r'(?:'
    r'\s+بعد\s+از\s+یک'
    r'|\s+گزارش[\s\-‌]*ها\s+می‌گه'
    r'|\s+(?:که|و|از|با|برای|در|به|را|این|آن|تا|یه|دیگه|پس|هم|رو|یک|یکی)'
    r')\s*$'
)


def _drop_repeated_title_tail(title: str) -> str:
    """Drop a trailing token/phrase that already appeared earlier in the title."""
    words = (title or '').split()
    if len(words) < 4:
        return title
    for k in range(min(4, len(words) // 2), 0, -1):
        tail = ' '.join(words[-k:])
        head = ' '.join(words[:-k])
        if tail.lower() in head.lower():
            return head.strip()
    last = words[-1]
    stem = last[:-1] if last.endswith('ی') and len(last) > 3 else ''
    if stem and stem in ' '.join(words[:-1]):
        return ' '.join(words[:-1]).strip()
    return title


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
    t = re.sub(r'^من\s+', '', t)
    # Soften trailing formal dots / quotes / ellipsis leftovers
    t = t.strip(' «»"\'…')
    t = re.sub(r'\s*[.…]{2,}\s*$', '', t)
    t = _drop_repeated_title_tail(t)
    t = _TITLE_TAIL_FILLER.sub('', t).strip('،,;؛:：—–- «»"\'…')
    # Keep titles scannable on mobile / card grids (hard cap ~60).
    max_len = 60
    if len(t) > max_len:
        cut = t[: max_len - 1]
        for sep in (' — ', ' – ', ' - ', '؛ ', '، ', ' «', ' "'):
            idx = cut.rfind(sep)
            if idx > 28:
                cut = cut[:idx]
                break
        else:
            sp = cut.rfind(' ')
            cut = cut[:sp] if sp > 28 else cut
        t = cut.rstrip('،,;؛:：—–- «»"\'…')
    t = _TITLE_TAIL_FILLER.sub('', t).strip('،,;؛:：—–- «»"\'…')
    t = _drop_repeated_title_tail(t)
    t = _TITLE_TAIL_FILLER.sub('', t).strip('،,;؛:：—–- «»"\'…')
    return t


def _polish_lead(text: str) -> str:
    """Keep the ZoomG lead to one or two clean sentences."""
    t = (text or '').strip()
    if not t:
        return ''
    t = re.sub(r'\s+همچنان\s*$', '', t)
    t = re.sub(r'[\s\-–—.]+$', '', t)
    parts = [p.strip() for p in re.split(r'(?<=[.!?؟۔])\s+', t) if p.strip()]
    t = ' '.join(parts[:2]).strip()
    if len(t) > 220:
        cut = t[:220]
        sp = cut.rfind(' ')
        t = (cut[:sp] if sp > 80 else cut).rstrip('،,;؛:：—–- ')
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


def _resolve_voice_base_url() -> str:
    """OpenAI-compatible base. Liara needs /api/v1/<workspaceId>."""
    base = (
        os.environ.get('BLOG_VOICE_BASE_URL')
        or os.environ.get('OPENAI_BASE_URL')
        or 'https://api.openai.com/v1'
    ).rstrip('/')
    # Common misconfig: https://ai.liara.ir/api  (missing /v1/<id>)
    if re.fullmatch(r'https?://ai\.liara\.ir/api', base, flags=re.I):
        logger.warning(
            'BLOG_VOICE_BASE_URL looks incomplete (%s); '
            'expected https://ai.liara.ir/api/v1/<workspaceId>',
            base,
        )
    return base


_MAX_TOKENS = {
    'title': 80,
    'excerpt': 160,
    'body': 1600,
}

_DEFAULT_VOICE_MODEL = 'google/gemini-2.5-flash-lite'

_llm_skip_reason = ''


def _is_liara_balance_error(text: str = '') -> bool:
    t = (text or '').lower()
    return 'balance must be higher' in t or (
        'insufficient' in t and 'balance' in t
    )


def _response_error_text(resp) -> str:
    try:
        data = resp.json()
        if isinstance(data, dict):
            err = data.get('error') or data.get('message') or data.get('detail')
            if isinstance(err, dict):
                err = err.get('message') or err.get('msg') or err
            return str(err or data)[:400]
    except Exception:
        pass
    return (getattr(resp, 'text', None) or '')[:400]


def _disable_llm(reason: str) -> None:
    global _llm_skip_reason
    _llm_skip_reason = (reason or 'llm unavailable').strip()[:400]
    logger.error('blog voice LLM disabled for this process: %s', _llm_skip_reason)


def reset_llm_circuit(reason: str = '') -> None:
    """Test helper — re-enable LLM calls in this process."""
    global _llm_skip_reason
    _llm_skip_reason = reason


def _resolve_voice_model() -> str:
    return (
        (os.environ.get('BLOG_VOICE_MODEL') or '').strip()
        or (os.environ.get('OPENAI_MODEL') or '').strip()
        or _DEFAULT_VOICE_MODEL
    )


def llm_circuit_reason() -> str:
    return _llm_skip_reason


def format_llm_user_error(raw: str = '') -> str:
    text = (raw or _llm_skip_reason or '').strip()
    if _is_liara_balance_error(text):
        return (
            'کیف پول لیارا برای مدل فعلی کافی نیست. '
            'موجودی باید از حداقل مدل بالاتر باشد '
            '(برای gpt-4o-mini حدود ۶۰ هزار تومان)، '
            'یا BLOG_VOICE_MODEL را به google/gemini-2.5-flash-lite تغییر دهید.'
        )
    return text[:400] or 'خطای لیارا'


def _llm_rewrite(text: str, *, kind: Kind) -> str | None:
    if _llm_skip_reason:
        return None
    api_key = (os.environ.get('BLOG_VOICE_API_KEY') or '').strip()
    if not api_key:
        return None
    base = _resolve_voice_base_url()
    model = _resolve_voice_model()
    kind_hint = _KIND_HINTS.get(kind, 'متن خبر را بازنویسی کن.')
    max_tokens = _MAX_TOKENS.get(kind, 1600)
    try:
        resp = requests.post(
            f'{base}/chat/completions',
            headers={
                'Authorization': f'Bearer {api_key}',
                'Content-Type': 'application/json',
            },
            json={
                'model': model,
                'temperature': 0.35,
                'max_tokens': max_tokens,
                'messages': [
                    {'role': 'system', 'content': _VOICE_SYSTEM},
                    {
                        'role': 'user',
                        'content': (
                            f'{kind_hint}\n\n'
                            'متن مبدأ را به فارسی مقالهٔ گیمینگ بازنویسی کن. '
                            'واقعیت‌ها را حفظ کن؛ نقل‌قول‌ها را فارسی داخل «» بنویس؛ '
                            'هیچ جملهٔ انگلیسی باقی نگذار '
                            '(به‌جز اسم بازی/برند/کنسول).\n'
                            f'---\n{text[:4500]}'
                        ),
                    },
                ],
            },
            timeout=90,
        )
    except Exception as exc:
        logger.warning('blog voice LLM failed: %s', exc)
        return None

    if resp.status_code >= 400:
        err = _response_error_text(resp)
        if _is_liara_balance_error(err) or resp.status_code in (402, 403):
            _disable_llm(err or f'HTTP {resp.status_code}')
        else:
            logger.warning('blog voice LLM HTTP %s: %s', resp.status_code, err)
        return None

    try:
        data = resp.json()
        content = (
            ((data.get('choices') or [{}])[0].get('message') or {}).get('content')
            or ''
        ).strip()
    except Exception as exc:
        logger.warning('blog voice LLM parse failed: %s', exc)
        return None
    cleaned = strip_llm_artifacts(content)
    if not cleaned:
        return None
    if has_untranslated_english(cleaned, kind=kind):
        logger.warning(
            'blog voice LLM left English (%s); rejecting for fallback',
            kind,
        )
        return None
    return cleaned


def rewrite_fa_genz_ux(
    text: str,
    *,
    kind: Kind = 'body',
    skip_llm: bool = False,
) -> str:
    """Rewrite Persian blog copy for Coremega Gen Z gaming voice.

    Prefer optional LLM; always fall back to colloquial map + shorter lines.
    Preserves paragraph breaks so ZoomG HTML stays short and readable.
    """
    raw = (text or '').strip()
    if not raw:
        return ''

    llm = None if skip_llm else _llm_rewrite(raw, kind=kind)
    raw = strip_llm_artifacts(llm or raw)

    if kind == 'title':
        return _punch_up_title(raw)

    if kind == 'excerpt':
        # Keep excerpt as one or two short sentences, not a wall of text.
        joined = ' '.join(p.strip() for p in re.split(r'\n+', raw) if p.strip())
        out = _voice_paragraph(joined, is_lead=True)
        return _polish_lead(out)

    paras = [p.strip() for p in re.split(r'\n+', raw) if p.strip()]
    if not paras:
        return ''

    voiced: list[str] = []
    for i, para in enumerate(paras):
        piece = _voice_paragraph(para, is_lead=(i == 0))
        if piece:
            voiced.append(piece)
    return '\n\n'.join(voiced).strip()
