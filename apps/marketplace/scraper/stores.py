"""Store search and WooCommerce variation parsing."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import quote

from .capacity import parse_capacity
from .http import fetch_json, fetch_text, sleep
from .matching import decode_html, strip_tags

STORE_CONFIG = {
    'halagame': {
        'api': 'https://halagame.ir/wp-json/wp/v2/product',
        'store_api': None,
    },
    'hajigame': {
        'api': 'https://hajigame.ir/wp-json/wp/v2/product',
        'store_api': None,
    },
    'yungcenter': {
        'api': 'https://yungcenter.com/wp-json/wp/v2/product',
        'store_api': None,
    },
    'nakhlmarket': {
        'api': 'https://nakhlmarket.com/wp-json/wp/v2/product',
        'store_api': 'https://nakhlmarket.com/wp-json/wc/store/v1/products',
    },
}


def extract_classic_variations(html: str) -> list[dict]:
    m = re.search(r'data-product_variations="([^"]+)"', html)
    if not m:
        return []
    try:
        return json.loads(decode_html(m.group(1)))
    except (json.JSONDecodeError, TypeError):
        return []


def extract_nakhl_variations(html: str) -> list[dict]:
    m = re.search(r'var allVariations\s*=\s*(\[[\s\S]*?\]);', html)
    if not m:
        return []
    try:
        return json.loads(m.group(1))
    except (json.JSONDecodeError, TypeError):
        return []


def extract_simple_price(html: str) -> int | None:
    patterns = [
        r'woocommerce-Price-amount[^>]*>\s*<bdi>([\d,]+)',
        r'"display_price"\s*:\s*(\d+)',
        r'([\d,]{4,})\s*تومان',
    ]
    for pattern in patterns:
        m = re.search(pattern, html)
        if m:
            n = int(str(m.group(1)).replace(',', ''))
            if n >= 1000:
                return n
    return None


def is_out_of_stock_page(html: str) -> bool:
    out = bool(re.search(r'out-of-stock|outofstock|اتمام موجودی|ناموجود', html))
    inn = bool(re.search(r'in-stock|instock|افزودن به سبد|خرید', html))
    return out and not inn


def search_store_html(base_url: str, query: str) -> list[dict]:
    url = f'{base_url}/?s={quote(query)}&post_type=product'
    html = fetch_text(url)
    products: list[dict] = []
    seen: set[str] = set()
    re1 = re.compile(
        r'<li[^>]*class="[^"]*product[^"]*"[\s\S]*?<a[^>]+href="(https?://[^"]+/product/[^"]+)"[^>]*>'
        r'[\s\S]*?(?:<h2[^>]*>([\s\S]*?)</h2>|<h3[^>]*>([\s\S]*?)</h3>)',
        re.I,
    )
    for m in re1.finditer(html):
        if len(products) >= 10:
            break
        link = m.group(1).split('?')[0]
        if link in seen:
            continue
        seen.add(link)
        title = strip_tags(m.group(2) or m.group(3) or link)
        products.append({'id': link, 'link': link, 'title': {'rendered': title}})

    if not products:
        re2 = re.compile(
            r'href="(https?://[^"]+/product/[^"]+)"[^>]*>([^<]{4,120})<', re.I
        )
        for m in re2.finditer(html):
            if len(products) >= 10:
                break
            link = m.group(1).split('?')[0]
            if link in seen:
                continue
            seen.add(link)
            products.append(
                {
                    'id': link,
                    'link': link,
                    'title': {'rendered': strip_tags(m.group(2))},
                }
            )
    return products


def search_store(store_id: str, query: str) -> list[dict]:
    cfg = STORE_CONFIG[store_id]
    api = cfg['api']
    url = f'{api}?search={quote(query)}&per_page=10'
    try:
        data = fetch_json(url)
        if isinstance(data, list):
            return data
    except Exception:
        pass

    try:
        soft = re.sub(r"[&':]", ' ', query).strip()
        data = fetch_json(f'{api}?search={quote(soft)}&per_page=10')
        if isinstance(data, list):
            return data
    except Exception:
        pass

    origin = re.sub(r'/wp-json/.*$', '', api)
    return search_store_html(origin, query)


def enrich_nakhl_via_store_api(product_id: Any) -> list[dict]:
    if not product_id or not str(product_id).isdigit():
        return []
    try:
        p = fetch_json(
            f'https://nakhlmarket.com/wp-json/wc/store/v1/products/{product_id}'
        )
        out: list[dict] = []
        for v in p.get('variations') or []:
            detail = fetch_json(
                f"https://nakhlmarket.com/wp-json/wc/store/v1/products/{v['id']}"
            )
            sleep(120)
            if not detail.get('is_in_stock'):
                continue
            attr_val = ' '.join(
                str(a.get('value', '')) for a in (v.get('attributes') or [])
            )
            cap = parse_capacity(attr_val)
            price = int(detail.get('prices', {}).get('price') or 0)
            if not cap or not price:
                continue
            out.append({'capacity': cap, 'price': price, 'in_stock': True})
        return out
    except Exception:
        return []


def collect_capacity_offers(
    *,
    game_id: str,
    store_id: str,
    link: str,
    title: str,
    html: str,
) -> list[dict]:
    offers: list[dict] = []
    classic = extract_classic_variations(html)
    nakhl = extract_nakhl_variations(html)
    variables = [*classic, *nakhl]

    for v in variables:
        if v.get('is_in_stock') is False:
            continue
        in_stock = (
            v.get('is_in_stock') is True
            or v.get('is_purchasable') is True
            or (v.get('is_in_stock') is None and v.get('is_purchasable') is not False)
        )
        attrs = ' '.join(str(x) for x in (v.get('attributes') or {}).values())
        cap = parse_capacity(attrs)
        price = int(v.get('display_price') or v.get('price') or 0)
        if not cap or not price or price < 1000 or not in_stock:
            continue
        offers.append(
            {
                'game_id': game_id,
                'store_id': store_id,
                'capacity': cap,
                'price': price,
                'in_stock': True,
                'product_url': link[:500],
                'product_title': title[:512],
            }
        )
    return offers
