"""Capacity parsing for WooCommerce variation attributes / titles."""
from __future__ import annotations

import re
from urllib.parse import unquote

from .matching import decode_html, normalize


def parse_capacity(raw: str = '') -> int | None:
    s = unquote(decode_html(str(raw))).lower()
    # nakhl quirky slug: capacity-two = 2, capacity-two-2 = 3
    if re.search(
        r'capacity-two-2|ظرفیت\s*3|ظرفیت\s*۳|ظرفیت-سوم|ظرفیت سوم|third|capacity[-_ ]?3',
        s,
    ):
        return 3
    if re.search(
        r'capacity-two(?!-)|ظرفیت\s*2|ظرفیت\s*۲|ظرفیت-دوم|ظرفیت دوم|second|capacity[-_ ]?2',
        s,
    ):
        return 2
    if re.search(
        r'capacity-one|ظرفیت\s*1|ظرفیت\s*۱|ظرفیت-اول|ظرفیت اول|first|capacity[-_ ]?1',
        s,
    ):
        return 1
    if re.search(r'اجاره', s) and re.search(r'سوم|3|۳', s):
        return 3
    return None


def parse_capacity_from_title(title: str = '') -> int | None:
    s = normalize(title)
    if re.search(r'ظرفیت\s*(اول|1|۱)', s) or re.search(r'capacity\s*1', s):
        return 1
    if re.search(r'ظرفیت\s*(دوم|2|۲)', s) or re.search(r'capacity\s*2', s):
        return 2
    if re.search(r'ظرفیت\s*(سوم|3|۳)', s) or re.search(r'capacity\s*3', s):
        return 3
    return None
