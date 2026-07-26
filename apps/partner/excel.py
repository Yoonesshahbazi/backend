"""Parse partner catalog Excel (openpyxl)."""
from __future__ import annotations

import io
import re
from typing import Any, BinaryIO

from openpyxl import Workbook, load_workbook

HEADER_ALIASES = {
    'نام بازی': 'title',
    'title': 'title',
    'game': 'title',
    'کنسول': 'console',
    'console': 'console',
    'ظرفیت ۱': 'cap1',
    'ظرفیت 1': 'cap1',
    'ظرفیت1': 'cap1',
    'قیمت ظرفیت ۱': 'price1',
    'قیمت ظرفیت 1': 'price1',
    'قیمت1': 'price1',
    'ظرفیت ۲': 'cap2',
    'ظرفیت 2': 'cap2',
    'ظرفیت2': 'cap2',
    'قیمت ظرفیت ۲': 'price2',
    'قیمت ظرفیت 2': 'price2',
    'قیمت2': 'price2',
    'ظرفیت ۳': 'cap3',
    'ظرفیت 3': 'cap3',
    'ظرفیت3': 'cap3',
    'قیمت ظرفیت ۳': 'price3',
    'قیمت ظرفیت 3': 'price3',
    'قیمت3': 'price3',
}

CANONICAL_HEADERS = [
    'نام بازی',
    'کنسول',
    'ظرفیت ۱',
    'قیمت ظرفیت ۱',
    'ظرفیت ۲',
    'قیمت ظرفیت ۲',
    'ظرفیت ۳',
    'قیمت ظرفیت ۳',
]


def _norm_header(cell) -> str:
    return re.sub(r'\s+', ' ', str(cell or '').strip())


def _truthy_cap(val) -> bool:
    if val is None or val == '':
        return False
    if isinstance(val, (int, float)):
        return int(val) != 0
    s = str(val).strip().lower()
    if s in ('', '0', 'false', 'no', 'خیر', 'ندارد', '-', '—'):
        return False
    return s in ('1', 'true', 'yes', 'دارد', 'بله', '✓', 'x', 'فعال')


def _parse_price(val) -> int | None:
    if val is None or val == '':
        return None
    if isinstance(val, (int, float)):
        n = int(val)
        return n if n > 0 else None
    s = str(val).strip().replace(',', '').replace('٬', '').replace(' ', '')
    s = re.sub(r'[^\d]', '', s)
    if not s:
        return None
    n = int(s)
    return n if n > 0 else None


def _parse_console(val: str) -> str:
    s = (val or '').strip().lower()
    if not s:
        return 'playstation'
    if 'xbox' in s or 'ایکس' in s:
        return 'xbox'
    return 'playstation'


def parse_catalog_workbook(stream: BinaryIO | bytes) -> list[dict[str, Any]]:
    if isinstance(stream, (bytes, bytearray)):
        stream = io.BytesIO(stream)
    wb = load_workbook(stream, read_only=True, data_only=True)
    ws = wb.active
    rows_iter = ws.iter_rows(values_only=True)
    try:
        header_row = next(rows_iter)
    except StopIteration:
        raise ValueError('فایل اکسل خالی است.')

    colmap: dict[int, str] = {}
    for idx, cell in enumerate(header_row):
        key = HEADER_ALIASES.get(_norm_header(cell))
        if key:
            colmap[idx] = key
    if 'title' not in colmap.values():
        raise ValueError('ستون «نام بازی» در ردیف اول یافت نشد.')

    out: list[dict[str, Any]] = []
    for raw in rows_iter:
        if not raw or all(c is None or str(c).strip() == '' for c in raw):
            continue
        data = {colmap[i]: raw[i] for i in colmap if i < len(raw)}
        title = str(data.get('title') or '').strip()
        if not title:
            continue
        console = _parse_console(str(data.get('console') or ''))
        offers = []
        for cap in (1, 2, 3):
            active = _truthy_cap(data.get(f'cap{cap}'))
            price = _parse_price(data.get(f'price{cap}'))
            if active and price:
                offers.append({'capacity': cap, 'price': price, 'in_stock': True})
            elif active and not price:
                raise ValueError(
                    f'برای «{title}» ظرفیت {cap} فعال است ولی قیمت ندارد.'
                )
        if not offers:
            continue
        out.append({'title': title, 'console': console, 'offers': offers})
    if not out:
        raise ValueError('هیچ ردیف معتبری در اکسل یافت نشد.')
    return out


def build_sample_workbook() -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = 'کاتالوگ'
    ws.append(CANONICAL_HEADERS)
    ws.append(
        [
            'EA Sports FC 25',
            'playstation',
            1,
            1_200_000,
            1,
            900_000,
            1,
            750_000,
        ]
    )
    ws.append(
        [
            'Call of Duty Black Ops 6',
            'xbox',
            '',
            '',
            1,
            1_100_000,
            1,
            850_000,
        ]
    )
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
