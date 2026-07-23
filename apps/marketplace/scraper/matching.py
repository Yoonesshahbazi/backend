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
}

# Non–legal-account / wrong catalog noise
REJECT_TITLE = re.compile(
    r'دیسک|disc|کارتریج|کارت\s*دانلود|download\s*card|'
    r'تابلو|هدست|دسته|کنسول|باندل|پکیج|شاسی|اسکین|برچسب|'
    r'sticker|skin|controller|headset|نینتندو|nintendo|'
    r'پک\s*بازی|اجاره|رنتال|rental|کرایه|'
    r'ps5\s*pro|ایکس\s*باکس\s*وان',
    re.I,
)

PHYSICAL_ONLY = re.compile(
    r'^(بازی|game)\b',
    re.I,
)

LEGAL_ACCOUNT = re.compile(r'اکانت\s*قانونی|legal\s*account', re.I)

GAME_ALIASES: dict[str, list[str]] = {
    'ps-gta6': ['GTA VI', 'Grand Theft Auto VI'],
    'ps-spiderman2': ['Spider-Man 2', 'Spider Man 2'],
    'ps-mk1-definitive': ['Mortal Kombat 1'],
    'ps-doom-dark-ages': ['Doom The Dark Ages', 'Doom: The Dark Ages'],
    'ps-ac-shadows': ["Assassin's Creed Shadows", 'Assassins Creed Shadows'],
    'ps-borderlands4': ['Borderlands 4'],
    'xb-halo': ['Halo Infinite اکانت'],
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
    if REJECT_TITLE.search(t):
        return False
    if not LEGAL_ACCOUNT.search(t):
        # bare "بازی X برای PS5" physical copies
        if PHYSICAL_ONLY.search(t.strip()):
            return False
        return False
    return True


def score_product(product: dict[str, Any], game) -> dict[str, Any]:
    title_obj = product.get('title') or {}
    if isinstance(title_obj, dict):
        raw_title = title_obj.get('rendered') or product.get('name') or ''
    else:
        raw_title = title_obj or product.get('name') or ''
    title = strip_tags(raw_title)
    n_title = normalize(title)
    tokens = significant_tokens(game.title)
    if not tokens:
        return {'score': -999, 'title': title, 'coverage': 0.0, 'legal': False}

    legal = is_legal_account_title(title)
    matched = sum(1 for t in tokens if t in n_title)
    coverage = matched / len(tokens)
    score = matched * 4

    if coverage < 0.6:
        score -= 20

    nums = re.findall(r'\b(?:\d+|ii|iii|iv|vi|vii|viii)\b', game.title, flags=re.I)
    for n in nums:
        nn = n.lower()
        if nn not in n_title and nn.replace('vi', '6') not in n_title:
            if not (nn == 'vi' and ('6' in n_title or 'vi' in n_title)):
                score -= 12
            else:
                score += 4
        else:
            score += 4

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

    if re.search(
        r'trilogy|vice city|miles morales|black flag|special package|پک بازی', n_title
    ):
        score -= 10

    g = normalize(game.title)
    if g and g in n_title:
        score += 10

    return {'score': score, 'title': title, 'coverage': coverage, 'legal': legal}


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
    # unique preserve order
    seen: set[str] = set()
    out: list[str] = []
    for q in ordered:
        q = (q or '').strip()
        if not q or q in seen:
            continue
        seen.add(q)
        out.append(q)
    return out
