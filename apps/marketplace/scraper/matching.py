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
}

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
        return {'score': -999, 'title': title, 'coverage': 0.0}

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

    if re.search(r'اکانت قانونی|legal account', n_title):
        score += 6
    if re.search(
        r'دیسک|disc|کارتریج|تابلو|هدست|دسته|کنسول|باندل|پکیج|شاسی|اسکین|برچسب|sticker|skin|controller|headset',
        n_title,
    ):
        score -= 20
    if re.search(
        r'trilogy|vice city|miles morales|black flag|special package|پک بازی', n_title
    ):
        score -= 10

    g = normalize(game.title)
    if g and g in n_title:
        score += 10

    return {'score': score, 'title': title, 'coverage': coverage}


def build_queries(game) -> list[str]:
    aliases = GAME_ALIASES.get(game.id, [])
    return [
        *aliases,
        game.title,
        f'{game.title} اکانت قانونی',
        game.title.replace(':', ' '),
    ]
