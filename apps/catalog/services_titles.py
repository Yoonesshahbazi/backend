"""Ensure catalog games always expose a Persian ``title_fa``."""

from __future__ import annotations

import logging
import re
import unicodedata

logger = logging.getLogger(__name__)

_PERSIAN_RE = re.compile(r'[\u0600-\u06FF]')

# Common catalog titles → preferred Persian label (avoids awkward machine output).
_KNOWN_TITLE_FA: dict[str, str] = {
    "marvel's spider-man 2": 'اسپایدرمن ۲',
    'marvels spider-man 2': 'اسپایدرمن ۲',
    'spider-man 2': 'اسپایدرمن ۲',
    'god of war ragnarök': 'خدای جنگ رگناروک',
    'god of war ragnarok': 'خدای جنگ رگناروک',
    'the last of us part ii': 'آخرین بازمانده از ما ۲',
    'the last of us part 2': 'آخرین بازمانده از ما ۲',
    'horizon forbidden west': 'هورایزن فوربیدن وست',
    'final fantasy xvi': 'فاینال فانتزی ۱۶',
    "demon's souls": 'دیمنز سولز',
    'ratchet & clank: rift apart': 'رچت و کلنک: ریفت اپارت',
    'gran turismo 7': 'گران توریسمو ۷',
    'astro bot': 'آسترو بات',
    'halo infinite': 'هیلو اینفینیت',
    'forza horizon 5': 'فورزا هورایزن ۵',
    'starfield': 'استارفیلد',
    'gears 5': 'گیرز ۵',
    'sea of thieves': 'سی آو تیوز',
    'microsoft flight simulator': 'مایکروسافت فلایت سیمولاتور',
    'ori and the will of the wisps': 'اوری و اراده‌ی ویسپ‌ها',
    'doom eternal': 'دوم اترنال',
    'doom: the dark ages': 'دوم: دارک ایجز',
    'indiana jones and the great circle': 'ایندینانا جونز و دایره بزرگ',
    "senua's saga: hellblade ii": 'هل‌بلید ۲',
    'grand theft auto vi': 'بازی GTA VI (6)',
    'gta vi': 'بازی GTA VI (6)',
    'gta 6': 'بازی GTA VI (6)',
    'ea sports fc 25': 'اف سی ۲۵',
    'ea sports fc 26': 'اف سی ۲۶',
    'ea sports fc 27': 'اف سی ۲۷',
    'fc 25': 'اف سی ۲۵',
    'fc 26': 'اف سی ۲۶',
    'fc 27': 'اف سی ۲۷',
    'borderlands 4': 'بوردرلندز ۴',
    "assassin's creed shadows": 'اسسینز کرید شدوز',
    'assassins creed shadows': 'اسسینز کرید شدوز',
    'mortal kombat 1': 'مورتال کامبت ۱',
}


def has_persian_script(text: str | None) -> bool:
    return bool(_PERSIAN_RE.search(text or ''))


def _norm_key(title: str) -> str:
    s = unicodedata.normalize('NFKD', (title or '').strip().lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r'[^\w\s&:\-]', '', s, flags=re.UNICODE)
    return re.sub(r'\s+', ' ', s).strip()


def known_title_fa(title: str) -> str:
    key = _norm_key(title)
    if not key:
        return ''
    if key in _KNOWN_TITLE_FA:
        return _KNOWN_TITLE_FA[key]
    # Soft match: strip edition suffixes
    for suffix in (
        ' deluxe edition',
        ' ultimate edition',
        ' standard edition',
        ' game of the year',
        ' goty',
        ' remastered',
        ' remake',
    ):
        if key.endswith(suffix):
            base = key[: -len(suffix)].strip()
            if base in _KNOWN_TITLE_FA:
                return _KNOWN_TITLE_FA[base]
    return ''


_DIGIT_FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')

# Rough English→Persian letter map for gaming-title phonetics (last resort).
_LATIN_PHONETIC = (
    ('sch', 'ش'),
    ('tch', 'چ'),
    ('ch', 'چ'),
    ('sh', 'ش'),
    ('th', 'ث'),
    ('ph', 'ف'),
    ('kh', 'خ'),
    ('zh', 'ژ'),
    ('gh', 'ق'),
    ('qu', 'کو'),
    ('ck', 'ک'),
    ('q', 'ک'),
    ('x', 'کس'),
    ('w', 'و'),
    ('y', 'ی'),
    ('a', 'ا'),
    ('b', 'ب'),
    ('c', 'ک'),
    ('d', 'د'),
    ('e', 'ه'),
    ('f', 'ف'),
    ('g', 'گ'),
    ('h', 'ه'),
    ('i', 'ی'),
    ('j', 'ج'),
    ('k', 'ک'),
    ('l', 'ل'),
    ('m', 'م'),
    ('n', 'ن'),
    ('o', 'و'),
    ('p', 'پ'),
    ('r', 'ر'),
    ('s', 'س'),
    ('t', 'ت'),
    ('u', 'و'),
    ('v', 'و'),
    ('z', 'ز'),
)


def phonetic_title_fa(title: str) -> str:
    """
    Latin → Persian phonetic spelling so the UI always has Persian script.

    Prefer machine translate / known map; this is only a last-resort filler.
    """
    raw = (title or '').strip()
    if not raw:
        return ''
    if has_persian_script(raw):
        return raw[:255]
    out: list[str] = []
    i = 0
    lower = raw.lower()
    while i < len(lower):
        ch = lower[i]
        if ch.isdigit():
            out.append(ch.translate(_DIGIT_FA))
            i += 1
            continue
        if not ch.isalpha():
            out.append(raw[i])  # keep original punctuation/spacing
            i += 1
            continue
        matched = False
        for eng, fa in _LATIN_PHONETIC:
            if lower.startswith(eng, i):
                out.append(fa)
                i += len(eng)
                matched = True
                break
        if not matched:
            out.append(ch)
            i += 1
    return ''.join(out)[:255]


def resolve_title_fa(
    title: str,
    title_fa: str | None = None,
    *,
    translate: bool = True,
) -> str:
    """
    Return a Persian display title.

    Prefer an existing ``title_fa`` that already contains Persian letters;
    otherwise use the known map, then machine translate, then phonetic
    fallback (never return Latin-only when a source title exists).
    """
    candidate = (title_fa or '').strip()
    if has_persian_script(candidate):
        return candidate[:255]

    en = (title or '').strip()
    mapped = known_title_fa(en) or known_title_fa(candidate)
    if mapped:
        return mapped[:255]

    if translate and en and not has_persian_script(en):
        try:
            from apps.common.services_blog import translate_to_fa

            out = (translate_to_fa(en, max_chars=255) or '').strip()
            if has_persian_script(out):
                return out[:255]
        except Exception as exc:
            logger.warning('title_fa translate failed for %r: %s', en[:80], exc)

    phonetic = phonetic_title_fa(en or candidate)
    if has_persian_script(phonetic):
        return phonetic[:255]

    # Absolute last resort (should be rare).
    return (candidate or en)[:255]


def ensure_game_title_fa(
    game, *, force: bool = False, save: bool = True, translate: bool = True
) -> bool:
    """
    Fill ``game.title_fa`` when missing / Latin-only.

    Returns True if the model field was changed.
    """
    current = (getattr(game, 'title_fa', None) or '').strip()
    if not force and has_persian_script(current):
        return False

    resolved = resolve_title_fa(
        getattr(game, 'title', '') or '',
        current,
        translate=translate,
    )
    if not resolved or resolved == current:
        if not current and resolved:
            game.title_fa = resolved[:255]
            if save:
                game.save(update_fields=['title_fa', 'updated_at'])
            return True
        return False

    game.title_fa = resolved[:255]
    if save:
        game.save(update_fields=['title_fa', 'updated_at'])
    return True


def backfill_missing_title_fa(
    *, limit: int = 0, force: bool = False, translate: bool = True
) -> dict:
    """Ensure all games have a Persian ``title_fa``. Returns stats."""
    import time

    from apps.catalog.models import Game

    qs = Game.objects.all().order_by('id')
    if limit and limit > 0:
        qs = qs[:limit]

    scanned = 0
    updated = 0
    still_latin = 0
    for game in qs.iterator(chunk_size=100):
        scanned += 1
        if not force and has_persian_script(game.title_fa):
            continue
        needs_network = translate and not known_title_fa(game.title or '')
        changed = ensure_game_title_fa(
            game, force=force, save=True, translate=translate
        )
        if changed:
            updated += 1
            if needs_network:
                time.sleep(0.35)
        if not has_persian_script(game.title_fa):
            still_latin += 1
    return {
        'scanned': scanned,
        'updated': updated,
        'still_latin': still_latin,
    }
