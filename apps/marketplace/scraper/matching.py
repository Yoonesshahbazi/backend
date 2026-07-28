"""Title normalization and product↔game matching."""
from __future__ import annotations

import html
import re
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
    r'ساوندترک|soundtrack|\bost\b',
    re.I,
)

PHYSICAL_ONLY = re.compile(
    r'^(بازی|game)\b',
    re.I,
)

LEGAL_ACCOUNT = re.compile(r'اکانت\s*قانونی|legal\s*account', re.I)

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
_NAMED_EDITIONS = [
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
    (r'fc|fifa|فیفا', 'fc'),
    (r'halo|هیلو', 'halo'),
    (r'forza|فورزا', 'forza'),
    (r'gears|گیرز', 'gears'),
]

GAME_ALIASES: dict[str, list[str]] = {
    'ps-gta6': ['GTA VI', 'Grand Theft Auto VI'],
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
        'اف سی 27',
        'فیفا 27',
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


def strip_tags(html_str: str = '') -> str:
    return re.sub(r'\s+', ' ', decode_html(re.sub(r'<[^>]+>', ' ', html_str))).strip()


def normalize(s: str = '') -> str:
    s = decode_html(s).lower()
    s = re.sub(r"['’:]", ' ', s)
    s = re.sub(r'[^a-z0-9\u0600-\u06ff\s]+', ' ', s, flags=re.I)
    return re.sub(r'\s+', ' ', s).strip()


def significant_tokens(title: str) -> list[str]:
    return [
        t
        for t in normalize(title).split(' ')
        if len(t) > 1 and t not in STOP_WORDS
    ]


def is_legal_account_title(title: str = '') -> bool:
    """Only legal-account listings are valid crawl targets."""
    t = decode_html(title)
    if not t:
        return False
    # Reject physical/misc first — even if the title spam-includes «اکانت قانونی».
    if REJECT_TITLE.search(t):
        return False
    if not LEGAL_ACCOUNT.search(t):
        return False
    return True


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


def extract_version_fingerprint(title: str) -> dict[str, Any]:
    """
    Extract franchise/edition identity so Black Ops 2 ≠ Black Ops 3,
    FC 25 ≠ FC 27, Spider-Man 2 ≠ Spider-Man, etc.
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

    # Number immediately after named edition (Black Ops 2, FC 27, …)
    edition_nums: dict[str, set[str]] = {}
    for pat, key in _NAMED_EDITIONS:
        for m in re.finditer(
            rf'(?:{pat})\s*([0-9]{{1,2}}|ii|iii|iv|v|vi|vii|viii)\b',
            n_ver,
        ):
            edition_nums.setdefault(key, set())
            tok = m.group(1)
            edition_nums[key].add(_ROMAN.get(tok, tok.lstrip('0') or '0'))

    return {
        'editions': editions,
        'numbers': sorted(numbers),
        'edition_nums': {k: sorted(v) for k, v in edition_nums.items()},
        'normalized': n_ver,
    }


def version_mismatch(game_title: str, product_title: str) -> str | None:
    """
    Return reason string if product clearly belongs to a different edition/version.
    None means OK (or not enough signal to reject).
    """
    g = extract_version_fingerprint(game_title)
    p = extract_version_fingerprint(product_title)

    shared = set(g['editions']) & set(p['editions'])

    def _seq(nums) -> set[str]:
        return {x for x in nums if len(x) <= 2}

    for ed in shared:
        g_nums = _seq(g['edition_nums'].get(ed) or []) or _seq(g['numbers'])
        p_nums = _seq(p['edition_nums'].get(ed) or []) or _seq(p['numbers'])
        if g_nums and p_nums and g_nums.isdisjoint(p_nums):
            return f'edition:{ed} game={sorted(g_nums)} product={sorted(p_nums)}'
        # Same edition family, game has explicit sequel, product missing/wrong
        g_ed = _seq(g['edition_nums'].get(ed) or [])
        p_ed = _seq(p['edition_nums'].get(ed) or [])
        if g_ed and p_ed and g_ed != p_ed:
            return f'edition_num:{ed} game={sorted(g_ed)} product={sorted(p_ed)}'

    game_fc = re.search(r'(?:fc|fifa|فیفا)\s*(\d{2})\b', g['normalized'])
    title_fc = re.search(r'(?:fc|fifa|فیفا)\s*(\d{2})\b', p['normalized'])
    if game_fc and title_fc and game_fc.group(1) != title_fc.group(1):
        return f'fc_year game={game_fc.group(1)} product={title_fc.group(1)}'

    g_seq = _seq(g['numbers'])
    p_seq = _seq(p['numbers'])
    if shared and g_seq and p_seq and g_seq.isdisjoint(p_seq):
        return f'franchise_version game={sorted(g_seq)} product={sorted(p_seq)}'

    return None


def score_product(product: dict[str, Any], game) -> dict[str, Any]:
    title_obj = product.get('title') or {}
    if isinstance(title_obj, dict):
        raw_title = title_obj.get('rendered') or product.get('name') or ''
    else:
        raw_title = title_obj or product.get('name') or ''
    title = strip_tags(raw_title)
    n_title = normalize(title)
    tokens = significant_tokens(game.title)
    # For scoring, include franchise words even if in STOP_WORDS for coverage
    score_tokens = [
        t
        for t in normalize(game.title).split(' ')
        if len(t) > 1 and t not in {'the', 'and', 'for', 'اکانت', 'قانونی', 'خرید', 'بازی', 'game'}
    ]
    if not score_tokens:
        score_tokens = tokens
    if not score_tokens:
        return {
            'score': -999,
            'title': title,
            'coverage': 0.0,
            'legal': False,
            'reject_reason': 'no_tokens',
        }

    legal = is_legal_account_title(title)
    matched = sum(1 for t in score_tokens if t in n_title)
    coverage = matched / len(score_tokens)
    score = matched * 4

    if coverage < 0.6:
        score -= 20

    mismatch = version_mismatch(game.title, title)
    if mismatch:
        # Hard reject different franchise editions / sequels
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
