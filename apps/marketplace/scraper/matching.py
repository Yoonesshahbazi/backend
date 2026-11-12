"""Title normalization and product↔game matching.

Online crawl hard order (enforced in runner + here):
  1) اکانت قانونی
  2) نوع کنسول (PS4 / PS5 / Xbox Series X|S) when explicit in title
  3) نام بازی
  4) فرانچایز / نسخه (2Kyy, MW4≠MW, BO7≠Cold War, …)
  5) موجودی / قیمت / ظرفیت — elsewhere; capacity never invented
"""
from __future__ import annotations

import html
import re
import unicodedata
from typing import Any


STOP_WORDS = {
    'the',
    'and',
    'for',
    'part',
    'edition',
    'definitive',
    'remastered',
    'game',
    'بازی',
    'اکانت',
    'قانونی',
    'خرید',
    'ظرفیت',
    'اشتراکی',
    'ps5',
    'ps4',
    'call',
    'of',
    'duty',  # franchise stem alone is not enough to match a specific entry
}

# Non–legal-account / wrong catalog noise (physical, accessories, collectibles)
REJECT_TITLE = re.compile(
    r'دیسک|disc|کارتریج|کارت\s*دانلود|download\s*card|'
    r'تابلو|هدست|دسته|کنسول|باندل|پکیج|شاسی|اسکین|برچسب|'
    r'sticker|skin|controller|headset|نینتندو|nintendo|'
    r'پک\s*بازی|اجاره|رنتال|rental|کرایه|'
    r'ps5\s*pro|ایکس\s*باکس\s*وان|'
    # Collectible / physical editions that are not legal-account SKUs
    r'steel\s*book|steelbook|استیل\s*بوک|استیلبوک|'
    r"collector'?s?\s*edition|کالکشنر|نسخه\s*کالکشنر|"
    r'فیگور|figure|مجسمه|'
    r'جعبه\s*فیزیکی|نسخه\s*فیزیکی|دیسک\s*فیزیکی|فیزیکی\s*اصل|'
    r'بلوری|blu-?ray|bluray|'
    r'گیفت\s*کارت|gift\s*card|کد\s*بازی|cd\s*key|steam\s*key|'
    r'کیس\s*بازی|game\s*case|آرت\s*بوک|art\s*book|'
    r'ساوندترک|soundtrack|\bost\b|'
    # Upgrade / add-on DLC packs (not the base legal-account SKU)
    r'definitive\s*edition\s*upgrade|'
    r'\bupgrade\b.{0,32}\b(?:full\s*)?dlc\b|'
    r'\b(?:full\s*)?dlc\b.{0,32}\bupgrade\b|'
    r'upgrade\s*(?:pack|kit|path)|'
    r'نسخه\s*ارتقا|آپگرید\s*(?:کامل|فول|dlc)|'
    # News / wiki pages that spam «اکانت قانونی» in the title
    r'رازها\s*و\s*حقایق|حقایق\s*کشف',
    re.I,
)

PHYSICAL_ONLY = re.compile(
    r'^(بازی|game)\b',
    re.I,
)

# «اکانت بازی» is the H1 many partner shops use for the same PSN SKU
# (قانونی often sits in the short description, not the heading). Disk/misc
# still die in REJECT_TITLE first. «اکانت ظرفیتی» alone is not enough.
LEGAL_ACCOUNT = re.compile(
    r'اکانت\s*قانونی|legal\s*account|اکانت\s*بازی',
    re.I,
)

# Roman / arabic edition markers
_ROMAN = {
    'i': '1',
    'ii': '2',
    'iii': '3',
    'iv': '4',
    'v': '5',
    'vi': '6',
    'vii': '7',
    'viii': '8',
    'ix': '9',
    'x': '10',
}

# Named sequels / sub-franchise keys that must align when present on the game
# Order matters for overlapping patterns: more specific first (cold war before black ops).
_NAMED_EDITIONS = [
    (r'cold\s*war|کلد\s*وار', 'coldwar'),
    (r'black\s*ops|بلک\s*اپس|بلکاپس', 'blackops'),
    (r'modern\s*warfare|مدرن\s*وارفر', 'modernwarfare'),
    (r'warzone|وارزون', 'warzone'),
    (r'ghosts?|گوست', 'ghosts'),
    (r'advanced\s*warfare', 'advancedwarfare'),
    (r'infinite\s*warfare', 'infinitewarfare'),
    (r'world\s*war|wwii|ww2', 'ww2'),
    (r'vanguard|ونگارد', 'vanguard'),
    (r'red\s*dead|رد\s*دد', 'reddead'),
    (r'gta|grand\s*theft\s*auto', 'gta'),
    (r'spider\s*man|اسپایدر\s*من', 'spiderman'),
    (r'assassin', 'assassins'),
    (r'god\s*of\s*war|خدای\s*جنگ', 'godofwar'),
    (r'last\s*of\s*us|آخرین\s*بازمانده', 'lastofus'),
    (r'horizon|هورایزن', 'horizon'),
    # Word-boundary so UFC / RFC do not match as EA FC
    (r'(?<![a-z])(?:ea\s+sports\s+)?fc(?![a-z])|(?<![a-z])fifa(?![a-z])|فیفا', 'fc'),
    (r'halo|هیلو', 'halo'),
    (r'forza|فورزا', 'forza'),
    (r'gears|گیرز', 'gears'),
    (r'\bnba\b', 'nba'),
    (r'\bwwe\b', 'wwe'),
    (r'madden', 'madden'),
    (r'top\s*spin|topspin', 'topspin'),
    # Numbered sequels that are easy to cross-match (BF1 ≠ BF6 ≠ BF2042)
    (r'battlefield|بتل[\s\-]*فیلد|بتلفیلد', 'battlefield'),
    (r'borderlands|بوردرلندز', 'borderlands'),
    (r'resident\s*evil|رزیدنت\s*ایول|رزیدنت\s*ایویل', 'residentevil'),
    (r'dead\s*space|دد\s*اسپیس', 'deadspace'),
    (r'diablo|دیابلو', 'diablo'),
    (r'far\s*cry|فار\s*کرای', 'farcry'),
    (r'witcher|ویچر', 'witcher'),
]

# Sports / annual titles that use 2Kyy (NBA 2K26, WWE 2K25, …)
_SPORTS_2K_EDITIONS = frozenset({'nba', 'wwe', 'madden', 'topspin'})

# Generic tokens ignored when detecting a shared franchise stem without a
# named-edition key (keeps "EA Sports FC" ≠ "EA Sports UFC").
_GENERIC_STEMS = frozenset(
    {
        'ea',
        'sports',
        'call',
        'duty',
        'ubisoft',
        'sony',
        'microsoft',
        'rockstar',
        'activision',
        'edition',
        'remastered',
        'definitive',
        'standard',
        'deluxe',
        'ultimate',
        'revolution',
        'remake',
        'legacy',
        'complete',
        'gold',
        'premium',
        'معتبر',
        'استاندارد',
        'دلوکس',
        'آلتیمیت',
    }
)

_PERSIAN_DIGITS = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

# Console generation signals (explicit in product HTML title)
_CONSOLE_PATTERNS: list[tuple[str, str]] = [
    (r'playstation\s*5|پلی[\s\-]*استیشن\s*(?:5|۵)|(?<![a-z])ps5(?![a-z])|پی\s*اس\s*۵', 'ps5'),
    (r'playstation\s*4|پلی[\s\-]*استیشن\s*(?:4|۴)|(?<![a-z])ps4(?![a-z])|پی\s*اس\s*۴', 'ps4'),
    (r'xbox\s*series\s*x|سری(?:ز)?\s*اکس|(?<![a-z])series\s*x(?![a-z])', 'xbox_series_x'),
    (r'xbox\s*series\s*s|سری(?:ز)?\s*اس|(?<![a-z])series\s*s(?![a-z])', 'xbox_series_s'),
    (r'xbox\s*series|ایکس\s*باکس\s*سری', 'xbox_series'),
    (r'xbox\s*one|ایکس\s*باکس\s*وان', 'xbox_one'),
    (r'(?<![a-z])xbox(?![a-z])|ایکس\s*باکس', 'xbox'),
    (r'playstation|پلی\s*استیشن', 'playstation'),
]

_PS_FAMILY = frozenset({'ps4', 'ps5', 'playstation'})
_XB_FAMILY = frozenset(
    {'xbox', 'xbox_one', 'xbox_series', 'xbox_series_x', 'xbox_series_s'}
)

GAME_ALIASES: dict[str, list[str]] = {
    'ps-gta6': [
        'GTA 6',
        'GTA VI',
        'Grand Theft Auto VI',
        'Grand Theft Auto 6',
    ],
    'ps-spiderman2': ['Spider-Man 2', 'Spider Man 2'],
    'ps-mk1-definitive': ['Mortal Kombat 1'],
    'ps-doom-dark-ages': ['Doom The Dark Ages', 'Doom: The Dark Ages'],
    'ps-ac-shadows': ["Assassin's Creed Shadows", 'Assassins Creed Shadows'],
    'ps-borderlands4': ['Borderlands 4'],
    'xb-halo': ['Halo Infinite اکانت'],
    'ps-ea-fc-27': [
        'EA Sports FC 27',
        'EA FC 27',
        'FC 27',
        'FC27',
        'FIFA 27',
        'Fc27 Standard Edition',
        'FC 27 Standard Edition',
        'FC 27 Ultimate Edition',
        'EA Sports FC 27 Ultimate Edition',
        'اف سی 27',
        'فیفا 27',
        'فیفا ۲۷',
    ],
    'ps-call-of-duty-modern-warfare-4-2026': [
        'Modern Warfare 4',
        'MW4',
        'Call of Duty MW4',
    ],
    'ps-the-blood-of-dawnwalker': [
        'The Blood of Dawnwalker',
        'Blood of Dawnwalker',
        'Dawnwalker',
        'بلاد آف داون واکر',
        'داون واکر',
    ],
}


def decode_html(str_: str = '') -> str:
    s = str(str_)
    s = (
        s.replace('&amp;', '&')
        .replace('&#8217;', "'")
        .replace('&#8220;', '"')
        .replace('&quot;', '"')
        .replace('&#8211;', '-')
        .replace('&#038;', '&')
        .replace('&nbsp;', ' ')
    )

    def _dec_num(m: re.Match) -> str:
        return chr(int(m.group(1)))

    def _dec_hex(m: re.Match) -> str:
        return chr(int(m.group(1), 16))

    s = re.sub(r'&#(\d+);', _dec_num, s)
    s = re.sub(r'&#x([0-9a-f]+);', _dec_hex, s, flags=re.I)
    return html.unescape(s)


def fold_arabic_letters(s: str) -> str:
    """Arabic yeh / kaf / alef maksura → Persian, so ظرفیت and قانونی still match."""
    return (
        str(s or '')
        .replace('\u064a', '\u06cc')
        .replace('\u0649', '\u06cc')
        .replace('\u0643', '\u06a9')
    )


def strip_tags(html_str: str = '') -> str:
    return re.sub(r'\s+', ' ', decode_html(re.sub(r'<[^>]+>', ' ', html_str))).strip()


# Strip before NFKD: TRADE MARK SIGN (™) otherwise becomes "tm" and
# "EA SPORTS FC™ 27" fails the FC-year regex (fc_year_missing).
_TRADEMARK_MARKS = re.compile(r'[™®©℠]')


def normalize(s: str = '') -> str:
    """Fold titles for matching: case, digits, and Latin diacritics (Yōtei=Yotei)."""
    s = fold_arabic_letters(decode_html(s).lower().translate(_PERSIAN_DIGITS))
    s = _TRADEMARK_MARKS.sub(' ', s)
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    s = re.sub(r"['’:]", ' ', s)
    s = re.sub(r'[^a-z0-9\u0600-\u06ff\s]+', ' ', s, flags=re.I)
    return re.sub(r'\s+', ' ', s).strip()


# SKU edition labels — same franchise/year should fold to one catalog row.
_SKU_EDITION_RE = re.compile(
    r'\b('
    r'standard|ultimate|deluxe|gold|definitive|complete|digital|'
    r'plus|vault|palace|legendary|enhanced|goty|game of the year'
    r')\b',
    re.I,
)
_FC_YEAR_RE = re.compile(r'\b(?:ea\s*sports\s*)?(?:fc|fifa)\s*(\d{2})\b', re.I)
_FC_GLUED_RE = re.compile(r'\b(?:fc|fifa)(\d{2})\b', re.I)


def fold_for_catalog(title: str = '') -> str:
    """Normalize title for catalog dedupe (FC27 Standard ≡ EA Sports FC 27).

    Strips SKU edition words and expands glued FC/FIFA years. Keeps year digits
    so FC 25 ≠ FC 27. Does not touch UFC (no trailing year glue).
    """
    s = normalize(title)
    if not s:
        return ''
    s = _FC_GLUED_RE.sub(r'ea sports fc \1', s)
    s = _FC_YEAR_RE.sub(r'ea sports fc \1', s)
    s = _SKU_EDITION_RE.sub(' ', s)
    s = re.sub(r'\bedition\b', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def _agent_dbg(hypothesis_id: str, location: str, message: str, data: dict) -> None:
    # #region agent log
    try:
        import json
        import time

        with open(
            '/Users/asanbar/Documents/data analysis/.cursor/debug-5e4fa8.log',
            'a',
            encoding='utf-8',
        ) as _df:
            _df.write(
                json.dumps(
                    {
                        'sessionId': '5e4fa8',
                        'runId': 'pre-fix',
                        'hypothesisId': hypothesis_id,
                        'location': location,
                        'message': message,
                        'data': data,
                        'timestamp': int(time.time() * 1000),
                    },
                    ensure_ascii=False,
                )
                + '\n'
            )
    except Exception:
        pass
    # #endregion


def shared_franchise_stems(game_title: str, product_title: str) -> set[str]:
    """Meaningful overlapping tokens used when a franchise has no named key."""
    gt = {
        t
        for t in significant_tokens(game_title)
        if not t.isdigit() and len(t) >= 5 and t not in _GENERIC_STEMS
    }
    pt = {
        t
        for t in significant_tokens(product_title)
        if not t.isdigit() and len(t) >= 5 and t not in _GENERIC_STEMS
    }
    return gt & pt


def significant_tokens(title: str) -> list[str]:
    return [
        t
        for t in normalize(title).split(' ')
        if len(t) > 1 and t not in STOP_WORDS
    ]


def is_legal_account_title(title: str = '') -> bool:
    """Only legal-account listings are valid crawl targets."""
    t = fold_arabic_letters(decode_html(title))
    if not t:
        return False
    # Reject physical/misc first — even if the title spam-includes «اکانت قانونی».
    if REJECT_TITLE.search(t):
        return False
    if not LEGAL_ACCOUNT.search(t):
        return False
    return True


def is_account_search_title(title: str = '') -> bool:
    """Search-hit gate: an account SKU, not disk/misc. Live page still needs قانونی."""
    t = decode_html(title or '')
    if not t or REJECT_TITLE.search(t):
        return False
    if is_legal_account_title(t):
        return True
    return bool(re.search(r'اکانت', t))


def has_capacity_signal(title: str = '') -> bool:
    """True when title/attrs hint at account capacity (1/2/3 / shared / full)."""
    from .capacity import parse_capacity, parse_capacity_from_title

    t = decode_html(title or '')
    if not t:
        return False
    if parse_capacity_from_title(t) is not None:
        return True
    if parse_capacity(t) is not None:
        return True
    return bool(
        re.search(
            r'ظرفیت|اشتراکی|shared|فول|full\s*access|capacity[-_\s]?[123]',
            t,
            re.I,
        )
    )


def extract_console_signals(title: str) -> set[str]:
    """Explicit console tokens in a product/page title (empty = unknown)."""
    raw = decode_html(title or '').lower()
    n = normalize(title)
    found: set[str] = set()
    # Cross-gen shorthand before normalize eats '&' (ps4&5, ps4/5, ps4 و 5)
    if re.search(
        r'ps4\s*[&/]\s*5|ps4\s*&\s*ps5|ps4\s*/\s*ps5|ps4\s*و\s*(?:ps)?5|'
        r'ps4\s*and\s*ps5|ps4\s*&\s*5',
        raw,
        re.I,
    ):
        found.update({'ps4', 'ps5'})
    for pat, key in _CONSOLE_PATTERNS:
        if re.search(pat, n, re.I):
            found.add(key)
    # After normalize, "ps4&5" becomes "ps4 5"
    if re.search(r'(?<![a-z])ps4\s+5(?!\d)', n):
        found.update({'ps4', 'ps5'})
    return found


def console_mismatch(game, title: str, extra: str = '') -> str | None:
    """
    Hard reject when the product title explicitly names the wrong console family
    or generation (PS4-only listing for a PS5-only catalog game, Xbox for PS, …).
    No console cue → None (do not invent / do not reject).

    `extra` is variation/attribute text (e.g. ظرفیت-1-ps5-اختصاصی) so a
    title without a console still cannot bind a PS5 SKU onto an Xbox game.
    """
    signals = extract_console_signals(f'{title} {extra}'.strip())
    if not signals:
        return None

    has_ps = bool(signals & _PS_FAMILY)
    has_xb = bool(signals & _XB_FAMILY)
    console = getattr(game, 'console', None) or ''
    platforms = {
        str(p).lower() for p in (getattr(game, 'platforms', None) or []) if p
    }
    series_signals = signals & {'xbox_series', 'xbox_series_x', 'xbox_series_s'}

    if console == 'playstation':
        if has_xb and not has_ps:
            return 'console_family xbox_for_ps'
        if platforms and platforms <= {'ps5'}:
            if 'ps4' in signals and 'ps5' not in signals:
                return 'console_gen ps4_only_for_ps5'
        if platforms and platforms <= {'ps4'}:
            if 'ps5' in signals and 'ps4' not in signals:
                return 'console_gen ps5_only_for_ps4'
    elif console == 'xbox':
        if has_ps and not has_xb:
            return 'console_family ps_for_xbox'
        # Series catalog game must not bind to an Xbox One–only listing
        if 'xbox_one' in signals and not series_signals:
            if 'xbox_one' not in platforms and 'xboxone' not in platforms:
                return 'console_gen xbox_one_only_for_series'

    return None


def _sports_2k_years(normalized: str) -> set[str]:
    """Years from NBA/WWE/… 2K25 style tokens (also bare 2k26)."""
    return {m.group(1) for m in re.finditer(r'2k\s*(\d{2})\b', normalized)}


def extract_version_fingerprint(title: str) -> dict[str, Any]:
    """
    Extract franchise/edition identity so Black Ops 2 ≠ Black Ops 3,
    FC 25 ≠ FC 27, NBA 2K25 ≠ 2K26, Spider-Man 2 ≠ Spider-Man, etc.
    """
    n = normalize(title)
    # Drop capacity / rental noise so "ظرفیت 2" is not treated as sequel 2
    n_ver = re.sub(
        r'ظرفیت\s*[123۱۲۳]|ظرفیت\s*(اول|دوم|سوم|یک|دو|سه)|'
        r'capacity\s*[123]|اشتراکی|فول|shared|full\s*access|'
        r'اکانت\s*قانونی|legal\s*account|خرید',
        ' ',
        n,
    )
    n_ver = re.sub(r'\s+', ' ', n_ver).strip()

    editions = sorted(
        {key for pat, key in _NAMED_EDITIONS if re.search(pat, n_ver)}
    )

    numbers: set[str] = set()
    for m in re.finditer(r'(?<![a-z0-9])(\d{1,4})(?![a-z0-9])', n_ver):
        numbers.add(m.group(1).lstrip('0') or '0')
    for m in re.finditer(
        r'(?<![a-z0-9])(x|ix|viii|vii|vi|v|iv|iii|ii|i)(?![a-z0-9])', n_ver
    ):
        numbers.add(_ROMAN.get(m.group(1), m.group(1)))

    for m in re.finditer(r'(?:part|بخش|قسمت)\s*(\d{1,2}|ii|iii|iv|v|vi)', n_ver):
        tok = m.group(1)
        numbers.add(_ROMAN.get(tok, tok.lstrip('0') or '0'))

    # 2K sports years (NBA 2K26) — digits sit inside the token, so add explicitly
    sports_years = _sports_2k_years(n_ver)
    numbers.update(sports_years)

    # Number immediately after named edition (Black Ops 2, FC 27, Ops7,
    # Battlefield 2042, …). Allow up to 4 digits so year-coded sequels count.
    edition_nums: dict[str, set[str]] = {}
    for pat, key in _NAMED_EDITIONS:
        for m in re.finditer(
            rf'(?:{pat})\s*([0-9]{{1,4}}|ii|iii|iv|v|vi|vii|viii)\b',
            n_ver,
        ):
            edition_nums.setdefault(key, set())
            tok = m.group(1)
            edition_nums[key].add(_ROMAN.get(tok, tok.lstrip('0') or '0'))
        # Number immediately BEFORE edition (25 EA Sports FC, 25 FIFA)
        for m in re.finditer(
            rf'(?<![a-z0-9])([0-9]{{1,4}}|ii|iii|iv|v|vi|vii|viii)\s+(?:{pat})\b',
            n_ver,
        ):
            edition_nums.setdefault(key, set())
            tok = m.group(1)
            edition_nums[key].add(_ROMAN.get(tok, tok.lstrip('0') or '0'))

    # Shop shorthand MW4 / MW 3. Bare «MW» is not a sequel number.
    mw_short = re.search(r'(?<![a-z0-9])mw\s*([1-4])(?![a-z0-9])', n_ver)
    if mw_short:
        if 'modernwarfare' not in editions:
            editions = sorted(set(editions) | {'modernwarfare'})
        edition_nums.setdefault('modernwarfare', set()).add(mw_short.group(1))
        numbers.add(mw_short.group(1))

    # Glued sequel digits missed by free-number scan (ops7 → also in numbers)
    for key, vals in edition_nums.items():
        numbers.update(vals)

    # Named sub-titles that are sequels without a digit (Village = RE8, …)
    if 'residentevil' in editions:
        if re.search(r'\bvillage\b|ویلیج', n_ver):
            edition_nums.setdefault('residentevil', set()).add('8')
            numbers.add('8')
        if re.search(r'\brequiem\b|رکوییم|ریکوییم', n_ver):
            edition_nums.setdefault('residentevil', set()).add('9')
            numbers.add('9')
        if re.search(r'\bbiohazard\b|بایوهزاردا', n_ver) and '7' not in (
            edition_nums.get('residentevil') or set()
        ):
            # Biohazard branding is typically RE7 when no other digit is present
            if not (edition_nums.get('residentevil') or set()):
                edition_nums.setdefault('residentevil', set()).add('7')
                numbers.add('7')

    # Attach 2Kyy to sports franchises present in the title
    if sports_years:
        for ed in editions:
            if ed in _SPORTS_2K_EDITIONS:
                edition_nums.setdefault(ed, set()).update(sports_years)
        # Bare "2K26" without nba/wwe still carries the year as a sports brand
        if not (set(editions) & _SPORTS_2K_EDITIONS):
            edition_nums.setdefault('sports2k', set()).update(sports_years)
            if 'sports2k' not in editions:
                editions = sorted(set(editions) | {'sports2k'})

    return {
        'editions': editions,
        'numbers': sorted(numbers),
        'edition_nums': {k: sorted(v) for k, v in edition_nums.items()},
        'sports_years': sorted(sports_years),
        'normalized': n_ver,
    }


def _short_seq(nums) -> set[str]:
    return {x for x in nums if len(x) <= 2}


def version_mismatch(game_title: str, product_title: str) -> str | None:
    """
    Return reason string if product clearly belongs to a different edition/version.
    None means OK (or not enough signal to reject).

    Hard rules:
    - Same named edition with disjoint sequel/year numbers
    - Game has explicit sequel/year on a shared edition, product omits it
      (MW4 ≠ bare Modern Warfare, BO7 ≠ Black Ops Cold War, 2K26 ≠ bare NBA)
    - Product has explicit sequel/year the game lacks (symmetric)
    - Cold War is not interchangeable with numbered Black Ops
    - FC / FIFA / 2K sports years must align when present
    """
    g = extract_version_fingerprint(game_title)
    p = extract_version_fingerprint(product_title)

    g_eds = set(g['editions'])
    p_eds = set(p['editions'])
    shared = g_eds & p_eds

    # Different named sub-franchises (Modern Warfare vs Infinite Warfare, …)
    if g_eds and p_eds and not shared:
        return f'edition_family game={sorted(g_eds)} product={sorted(p_eds)}'

    # Cold War vs numbered Black Ops (not Cold War)
    g_cold = 'coldwar' in g['editions']
    p_cold = 'coldwar' in p['editions']
    if g_cold != p_cold:
        g_bo = _short_seq(g['edition_nums'].get('blackops') or [])
        p_bo = _short_seq(p['edition_nums'].get('blackops') or [])
        if g_cold and (p_bo or ('blackops' in p['editions'] and not p_cold)):
            return 'edition:coldwar_vs_blackops'
        if p_cold and (g_bo or ('blackops' in g['editions'] and not g_cold)):
            return 'edition:coldwar_vs_blackops'

    for ed in shared:
        g_ed_full = set(g['edition_nums'].get(ed) or [])
        p_ed_full = set(p['edition_nums'].get(ed) or [])
        # Full set catches year-coded sequels (Battlefield 2042 ≠ 6)
        if g_ed_full and p_ed_full and g_ed_full.isdisjoint(p_ed_full):
            return (
                f'edition:{ed} game={sorted(g_ed_full)} '
                f'product={sorted(p_ed_full)}'
            )
        g_ed = _short_seq(g_ed_full)
        p_ed = _short_seq(p_ed_full)
        g_nums = g_ed or _short_seq(g['numbers'])
        p_nums = p_ed or _short_seq(p['numbers'])
        if g_nums and p_nums and g_nums.isdisjoint(p_nums):
            return f'edition:{ed} game={sorted(g_nums)} product={sorted(p_nums)}'
        if g_ed and p_ed and g_ed != p_ed:
            return f'edition_num:{ed} game={sorted(g_ed)} product={sorted(p_ed)}'
        # Asymmetric sequel — allow free numbers on the other side to satisfy
        if g_ed_full and not p_ed_full:
            p_any = p_nums or _short_seq(p['numbers']) or set(p['numbers'])
            if not p_any or g_ed_full.isdisjoint(p_any):
                return (
                    f'edition_missing:{ed} game={sorted(g_ed_full)} product=none'
                )
        if p_ed_full and not g_ed_full:
            g_any = g_nums or _short_seq(g['numbers']) or set(g['numbers'])
            if not g_any or p_ed_full.isdisjoint(g_any):
                return (
                    f'edition_extra:{ed} game=none product={sorted(p_ed_full)}'
                )

    def _fc_year(normalized: str) -> str | None:
        m = re.search(
            r'(?:(?<![a-z])(?:ea\s+sports\s+)?fc(?![a-z])|(?<![a-z])fifa(?![a-z])|فیفا)'
            r'\s*(\d{2})\b',
            normalized,
        )
        if m:
            return m.group(1)
        m = re.search(
            r'(?<![a-z0-9])(\d{2})\s+'
            r'(?:(?<![a-z])(?:ea\s+sports\s+)?fc(?![a-z])|(?<![a-z])fifa(?![a-z])|فیفا)',
            normalized,
        )
        return m.group(1) if m else None

    g_fc_y = _fc_year(g['normalized'])
    p_fc_y = _fc_year(p['normalized'])
    if g_fc_y and p_fc_y and g_fc_y != p_fc_y:
        return f'fc_year game={g_fc_y} product={p_fc_y}'
    if g_fc_y and not p_fc_y and 'fc' in shared:
        return f'fc_year_missing game={g_fc_y}'
    if p_fc_y and not g_fc_y and 'fc' in shared:
        return f'fc_year_extra product={p_fc_y}'

    g_sy = set(g.get('sports_years') or [])
    p_sy = set(p.get('sports_years') or [])
    if g_sy and p_sy and g_sy.isdisjoint(p_sy):
        return f'sports_2k_year game={sorted(g_sy)} product={sorted(p_sy)}'
    if g_sy and not p_sy:
        return f'sports_2k_missing game={sorted(g_sy)}'
    if p_sy and not g_sy:
        return f'sports_2k_extra product={sorted(p_sy)}'

    g_seq = _short_seq(g['numbers'])
    p_seq = _short_seq(p['numbers'])
    if shared and g_seq and p_seq and g_seq.isdisjoint(p_seq):
        return f'franchise_version game={sorted(g_seq)} product={sorted(p_seq)}'
    # Shared franchise, game has short sequel digits, product has none —
    # skip when a shared edition already has aligning edition_nums (Ops7 glue).
    if shared and g_seq and not p_seq:
        aligned = False
        for ed in shared:
            g_ed = _short_seq(g['edition_nums'].get(ed) or [])
            p_ed = _short_seq(p['edition_nums'].get(ed) or [])
            if g_ed and p_ed and not g_ed.isdisjoint(p_ed):
                aligned = True
                break
            if g_ed and p_seq and not g_ed.isdisjoint(p_seq):
                aligned = True
                break
        if not aligned:
            linked = set()
            for ed in shared:
                linked |= _short_seq(g['edition_nums'].get(ed) or [])
            if linked or any(n.isdigit() and 1 <= int(n) <= 20 for n in g_seq):
                return f'franchise_version_missing game={sorted(g_seq)} product=none'

    # Fallback for franchises not (yet) in _NAMED_EDITIONS: shared stem +
    # conflicting short sequel numbers (e.g. Borderlands 3 ≠ 4).
    if g_seq and p_seq and g_seq.isdisjoint(p_seq):
        stems = shared_franchise_stems(game_title, product_title)
        if stems:
            return (
                f'franchise_stem_version game={sorted(g_seq)} '
                f'product={sorted(p_seq)} stems={sorted(stems)}'
            )

    return None


def _score_tokens_for(source: str) -> list[str]:
    """Tokens used for product↔game coverage, including short sequel digits."""
    skip = {'the', 'and', 'for', 'اکانت', 'قانونی', 'خرید', 'بازی', 'game'}
    toks: list[str] = []
    for t in normalize(source).split(' '):
        if not t or t in skip:
            continue
        if len(t) > 1 or (t.isdigit() and len(t) <= 2):
            toks.append(t)
    return toks


def _token_in_normalized_title(token: str, n_title: str, compact_title: str) -> bool:
    bounded = rf'(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])'
    if len(token) <= 2 or token.isdigit():
        if re.search(bounded, n_title):
            return True
    elif token in n_title or token.replace(' ', '') in compact_title:
        return True
    roman = _ROMAN.get(token)
    if roman and re.search(rf'(?<![a-z0-9]){re.escape(roman)}(?![a-z0-9])', n_title):
        return True
    if token.isdigit():
        want = token.lstrip('0') or '0'
        for rom, num in _ROMAN.items():
            if num == want and re.search(
                rf'(?<![a-z0-9]){re.escape(rom)}(?![a-z0-9])', n_title
            ):
                return True
    return False


def _best_alias_coverage(n_title: str, compact_title: str, game) -> tuple[float, int]:
    """Best token coverage across catalog title and GAME_ALIASES (GTA 6 ≡ VI)."""
    sources = [game.title, *GAME_ALIASES.get(getattr(game, 'id', '') or '', [])]
    best_cov = 0.0
    best_matched = 0
    for src in sources:
        toks = _score_tokens_for(src)
        if not toks:
            continue
        matched = sum(
            1 for t in toks if _token_in_normalized_title(t, n_title, compact_title)
        )
        cov = matched / len(toks)
        if cov > best_cov or (cov == best_cov and matched > best_matched):
            best_cov = cov
            best_matched = matched
    return best_cov, best_matched


def score_product(product: dict[str, Any], game) -> dict[str, Any]:
    title_obj = product.get('title') or {}
    if isinstance(title_obj, dict):
        raw_title = title_obj.get('rendered') or product.get('name') or ''
    else:
        raw_title = title_obj or product.get('name') or ''
    title = strip_tags(raw_title)
    n_title = normalize(title)
    compact_title = n_title.replace(' ', '')
    coverage, matched = _best_alias_coverage(n_title, compact_title, game)
    if not _score_tokens_for(game.title) and coverage <= 0:
        return {
            'score': -999,
            'title': title,
            'coverage': 0.0,
            'legal': False,
            'reject_reason': 'no_tokens',
        }

    legal = is_legal_account_title(title)
    score = matched * 4

    if coverage < 0.6:
        score -= 20

    # 2) Console type — hard reject when explicit mismatch
    c_mis = console_mismatch(game, title)
    if c_mis:
        return {
            'score': -500,
            'title': title,
            'coverage': coverage,
            'legal': legal,
            'reject_reason': c_mis,
        }

    # 3–4) Game name + franchise/version
    mismatch = version_mismatch(game.title, title)
    if mismatch:
        return {
            'score': -500,
            'title': title,
            'coverage': coverage,
            'legal': legal,
            'reject_reason': mismatch,
        }

    nums = re.findall(r'\b(?:\d+|ii|iii|iv|vi|vii|viii)\b', game.title, flags=re.I)
    for n in nums:
        nn = n.lower()
        if nn not in n_title and nn.replace('vi', '6') not in n_title:
            if not (nn == 'vi' and ('6' in n_title or 'vi' in n_title)):
                score -= 12
            else:
                score += 4
        else:
            score += 8

    for m in re.finditer(r'2k\s*(\d{2})', normalize(game.title)):
        year = m.group(1)
        if f'2k{year}' in compact_title:
            score += 14
        else:
            score -= 40

    game_fc = re.search(r'(?:fc|fifa|فیفا)\s*(\d{2})\b', normalize(game.title))
    title_fc = re.search(r'(?:fc|fifa|فیفا)\s*(\d{2})\b', n_title)
    if game_fc and title_fc and game_fc.group(1) != title_fc.group(1):
        score -= 40
    elif game_fc and not title_fc:
        score -= 6
    elif game_fc and title_fc and game_fc.group(1) == title_fc.group(1):
        score += 14

    if game.console == 'playstation':
        if re.search(r'ps5|ps4|playstation|پلی', n_title):
            score += 3
        if re.search(r'xbox|ایکس باکس', n_title) and not re.search(
            r'ps5|playstation|پلی', n_title
        ):
            score -= 15
    else:
        if re.search(r'xbox|ایکس باکس', n_title):
            score += 3
        if re.search(r'ps5|playstation|پلی استیشن', n_title) and not re.search(
            r'xbox', n_title
        ):
            score -= 12

    if legal:
        score += 20
    elif is_account_search_title(title):
        # H1/card often says «اکانت بازی»; قانونی may live in <title>. Don't bury it.
        score += 4
    else:
        score -= 40

    if REJECT_TITLE.search(title):
        score -= 50

    # Prefer SKUs that already declare capacity in the title (capacity last in
    # page parse, but a capacity cue in search results is a strong signal).
    if has_capacity_signal(title):
        score += 10
    else:
        score -= 4

    if re.search(
        r'trilogy|vice city|miles morales|black flag|special package|پک بازی', n_title
    ):
        score -= 10

    g = normalize(game.title)
    if g and g in n_title:
        score += 10

    return {
        'score': score,
        'title': title,
        'coverage': coverage,
        'legal': legal,
        'reject_reason': '',
    }


def build_queries(game) -> list[str]:
    """Prefer legal-account queries first so search hits the right products."""
    aliases = GAME_ALIASES.get(game.id, [])
    soft = game.title.replace(':', ' ')
    ordered = [
        f'{game.title} اکانت قانونی',
        f'{soft} اکانت قانونی',
        *[f'{a} اکانت قانونی' for a in aliases],
        *aliases,
        game.title,
        soft,
    ]
    seen: set[str] = set()
    out: list[str] = []
    for q in ordered:
        q = (q or '').strip()
        if not q or q in seen:
            continue
        seen.add(q)
        out.append(q)
    return out
