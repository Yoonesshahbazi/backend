"""Capacity parsing for WooCommerce variation attributes / titles."""
from __future__ import annotations

import re
from urllib.parse import unquote

from .matching import decode_html, fold_arabic_letters, normalize


RENTAL = re.compile(r'اجاره|رنتال|rental|کرایه', re.I)


def parse_capacity(raw: str = '') -> int | None:
    s = fold_arabic_letters(unquote(decode_html(str(raw))).lower())
    if RENTAL.search(s):
        return None

    # Shared / online-only → capacity 3
    if re.search(r'اشتراکی|shared', s) and not re.search(
        r'ظرفیت\s*[12۱۲]|capacity[-_ ]?[12]|اول|دوم|first|second', s
    ):
        return 3

    # Full / offline-only → capacity 1
    if re.search(
        r'\bفول\b|full\s*access|فقط\s*آفلاین|ظرفیت\s*کامل|ظرفیت-کامل|\bکامل\b',
        s,
    ) and not re.search(
        r'ظرفیت\s*[23۲۳]|capacity[-_ ]?[23]|دوم|سوم|second|third', s
    ):
        return 1

    # nakhl quirky slug: capacity-two = 2, capacity-two-2 = 3
    if re.search(
        r'capacity-two-2|ظرفیت\s*3|ظرفیت\s*۳|ظرفیت[-_]3|ظرفیت[-_]۳|'
        r'ظرفیت-سوم|ظرفیت سوم|third|capacity[-_ ]?3|'
        r'ظرفیت\s*سه\b',
        s,
    ):
        return 3
    if re.search(
        r'capacity-two(?!-)|ظرفیت\s*2|ظرفیت\s*۲|ظرفیت[-_]2|ظرفیت[-_]۲|'
        r'ظرفیت-دوم|ظرفیت دوم|second|capacity[-_ ]?2|'
        r'ظرفیت\s*دو\b',
        s,
    ):
        return 2
    if re.search(
        r'capacity-one|ظرفیت\s*1|ظرفیت\s*۱|ظرفیت[-_]1|ظرفیت[-_]۱|'
        r'ظرفیت-اول|ظرفیت اول|first|capacity[-_ ]?1|'
        r'ظرفیت\s*یک\b',
        s,
    ):
        return 1
    return None


def parse_capacity_from_title(title: str = '') -> int | None:
    s = normalize(title)
    if RENTAL.search(s):
        return None
    if re.search(r'اشتراکی|shared', s):
        return 3
    if re.search(r'\bفول\b|full access|فقط آفلاین', s) and not re.search(
        r'ظرفیت\s*(2|3|۲|۳|دوم|سوم)', s
    ):
        return 1
    if re.search(r'ظرفیت\s*(اول|1|۱|یک)', s) or re.search(r'capacity\s*1', s):
        return 1
    if re.search(r'ظرفیت\s*(دوم|2|۲|دو)', s) or re.search(r'capacity\s*2', s):
        return 2
    if re.search(r'ظرفیت\s*(سوم|3|۳|سه)', s) or re.search(r'capacity\s*3', s):
        return 3
    return None
