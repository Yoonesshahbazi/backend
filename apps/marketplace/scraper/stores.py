"""Store search and WooCommerce variation / price parsing."""
from __future__ import annotations

import json
import re
from typing import Any
from urllib.parse import quote

from .capacity import parse_capacity, parse_capacity_from_title
from .constants import MAX_PRICE, MIN_PRICE
from .http import fetch_json, fetch_text
from .throttle import polite_pause
from .matching import (
    REJECT_TITLE,
    console_mismatch,
    decode_html,
    is_legal_account_title,
    strip_tags,
)

STORE_CONFIG = {
    'halagame': {
        'api': 'https://halagame.ir/wp-json/wp/v2/product',
        'store_api': None,
        'origin': 'https://halagame.ir',
    },
    'hajigame': {
        'api': 'https://hajigame.ir/wp-json/wp/v2/product',
        'store_api': None,
        'origin': 'https://hajigame.ir',
    },
    'yungcenter': {
        'api': 'https://yungcenter.com/wp-json/wp/v2/product',
        'store_api': 'https://yungcenter.com/wp-json/wc/store/v1/products',
        'origin': 'https://yungcenter.com',
    },
    'nakhlmarket': {
        'api': 'https://nakhlmarket.com/wp-json/wp/v2/product',
        'store_api': 'https://nakhlmarket.com/wp-json/wc/store/v1/products',
        'origin': 'https://nakhlmarket.com',
    },
    'gamesysshop': {
        'api': 'https://gamesysshop.com/wp-json/wp/v2/product',
        'store_api': 'https://gamesysshop.com/wp-json/wc/store/v1/products',
        'origin': 'https://gamesysshop.com',
    },
    'p4game': {
        'api': 'https://p4game.net/wp-json/wp/v2/product',
        'store_api': 'https://p4game.net/wp-json/wc/store/v1/products',
        'origin': 'https://p4game.net',
    },
    'parsconsole': {
        'api': 'https://parsconsole.com/wp-json/wp/v2/product',
        'store_api': 'https://parsconsole.com/wp-json/wc/store/v1/products',
        'origin': 'https://parsconsole.com',
    },
    'pspro': {
        'api': 'https://pspro.ir/wp-json/wp/v2/product',
        'store_api': 'https://pspro.ir/wp-json/wc/store/v1/products',
        'origin': 'https://pspro.ir',
    },
    'cdkeyshare': {
        'api': 'https://www.cdkeyshare.ir/wp-json/wp/v2/product',
        'store_api': 'https://www.cdkeyshare.ir/wp-json/wc/store/v1/products',
        'origin': 'https://www.cdkeyshare.ir',
    },
    'dragonshop': {
        'api': 'https://dragon-shop.ir/wp-json/wp/v2/product',
        'store_api': 'https://dragon-shop.ir/wp-json/wc/store/v1/products',
        'origin': 'https://dragon-shop.ir',
    },
    'vgstore': {
        'api': 'https://vg-store.ir/wp-json/wp/v2/product',
        'store_api': 'https://vg-store.ir/wp-json/wc/store/v1/products',
        'origin': 'https://vg-store.ir',
    },
    'gameplayiran': {
        'api': 'https://game-play-iran.com/wp-json/wp/v2/product',
        'store_api': 'https://game-play-iran.com/wp-json/wc/store/v1/products',
        'origin': 'https://game-play-iran.com',
    },
    'ruppellgame': {
        'api': 'https://ruppellgame.com/wp-json/wp/v2/product',
        'store_api': 'https://ruppellgame.com/wp-json/wc/store/v1/products',
        'origin': 'https://ruppellgame.com',
    },
    'gameon1': {
        'api': 'https://gameon1.ir/wp-json/wp/v2/product',
        'store_api': 'https://gameon1.ir/wp-json/wc/store/v1/products',
        'origin': 'https://gameon1.ir',
    },
    'gameor': {
        'api': 'https://gameor.ir/wp-json/wp/v2/product',
        'store_api': 'https://gameor.ir/wp-json/wc/store/v1/products',
        'origin': 'https://gameor.ir',
    },
}

RENTAL_ATTR = re.compile(r'اجاره|رنتال|rental|کرایه', re.I)


def _clean_price_digits(raw: str) -> int | None:
    s = decode_html(str(raw))
    s = s.replace('\xa0', ' ').replace('&nbsp;', ' ')
    s = re.sub(r'[^\d]', '', s)
    if not s:
        return None
    n = int(s)
    return n if n >= 1000 else None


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


def extract_jsonld_product_price(html: str) -> int | None:
    """Sale price from schema.org Product (normalize IRR rials → toman)."""
    blocks = re.findall(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>',
        html,
        flags=re.I,
    )
    for block in blocks:
        try:
            data = json.loads(block)
        except json.JSONDecodeError:
            continue
        items = data if isinstance(data, list) else [data]
        for item in items:
            nodes = item.get('@graph') if isinstance(item, dict) else None
            for node in nodes or items:
                if not isinstance(node, dict):
                    continue
                types = node.get('@type')
                type_list = types if isinstance(types, list) else [types]
                if 'Product' not in type_list:
                    continue
                offers = node.get('offers')
                if not offers:
                    continue
                offer_list = offers if isinstance(offers, list) else [offers]
                for offer in offer_list:
                    if not isinstance(offer, dict):
                        continue
                    avail = str(offer.get('availability') or '')
                    if 'OutOfStock' in avail:
                        continue
                    price = None
                    currency = (offer.get('priceCurrency') or '').upper()
                    specs = offer.get('priceSpecification')
                    if isinstance(specs, list):
                        for spec in specs:
                            if not isinstance(spec, dict):
                                continue
                            # skip ListPrice / strikethrough
                            ptype = str(spec.get('priceType') or '')
                            if 'ListPrice' in ptype:
                                continue
                            price = _clean_price_digits(spec.get('price'))
                            currency = (spec.get('priceCurrency') or currency).upper()
                            if price:
                                break
                    if price is None:
                        price = _clean_price_digits(offer.get('price'))
                    if not price:
                        # AggregateOffer
                        price = _clean_price_digits(
                            offer.get('lowPrice') or offer.get('highPrice')
                        )
                    if not price:
                        continue
                    # Woo schema often stores rials (×10 vs displayed toman)
                    if currency == 'IRR' and price >= 1_000_000 and price % 10 == 0:
                        price = price // 10
                    if 80_000 <= price <= 12_000_000:
                        return price
    return None


def extract_summary_price(html: str) -> int | None:
    """Main product price from entry-summary (not related products)."""
    patterns = [
        r'entry-summary[\s\S]{0,4000}?price[\s\S]{0,400}?<ins[^>]*>[\s\S]{0,200}?<bdi>([^<]+)',
        r'entry-summary[\s\S]{0,4000}?woocommerce-Price-amount[^>]*>\s*<bdi>([^<]+)',
        r'class="summary[\s\S]{0,4000}?price[\s\S]{0,400}?<ins[^>]*>[\s\S]{0,200}?<bdi>([^<]+)',
        r'class="summary[\s\S]{0,4000}?woocommerce-Price-amount[^>]*>\s*<bdi>([^<]+)',
    ]
    for pattern in patterns:
        m = re.search(pattern, html, flags=re.I)
        if m:
            n = _clean_price_digits(m.group(1))
            if n and 80_000 <= n <= 12_000_000:
                return n
    return None


def extract_single_product_price(html: str) -> int | None:
    """Theme product price (.single_price), not installment widgets."""
    patterns = (
        # Sale price inside <ins> beats the struck-through <del> list price.
        r'class="[^"]*single_price[^"]*"[\s\S]{0,900}?'
        r'<ins[^>]*>[\s\S]{0,250}?<bdi>([^<]+)',
        r'mweb-price-wrapper[\s\S]{0,900}?'
        r'<ins[^>]*>[\s\S]{0,250}?<bdi>([^<]+)',
        r'class="[^"]*single_price[^"]*"[\s\S]{0,500}?'
        r'woocommerce-Price-amount[^>]*>\s*<bdi>([^<]+)',
        r'mweb-price-wrapper[\s\S]{0,700}?'
        r'woocommerce-Price-amount[^>]*>\s*<bdi>([^<]+)',
    )
    for pattern in patterns:
        m = re.search(pattern, html, flags=re.I)
        if not m:
            continue
        n = _clean_price_digits(m.group(1))
        if n and MIN_PRICE <= n <= MAX_PRICE:
            return n
    return None


def extract_simple_price(html: str) -> int | None:
    """Best-effort product page price (SKU → summary → JSON-LD → legacy)."""
    price = extract_single_product_price(html)
    if price:
        return price
    price = extract_summary_price(html)
    if price:
        return price
    price = extract_jsonld_product_price(html)
    if price:
        return price
    # Summary already showed a price (including 0). Do not read a related
    # product further down the page.
    if re.search(
        r'(?:entry-summary|class="summary)[\s\S]{0,5000}?woocommerce-Price-amount',
        html,
        flags=re.I,
    ):
        return None
    # last resort: first in-range amount near "افزودن به سبد"
    m = re.search(
        r'افزودن به سبد[\s\S]{0,800}?woocommerce-Price-amount[^>]*>\s*<bdi>([^<]+)',
        html,
        flags=re.I,
    )
    if m:
        n = _clean_price_digits(m.group(1))
        if n and 80_000 <= n <= 12_000_000:
            return n
    return None


def is_out_of_stock_page(html: str) -> bool:
    summary = ''
    m = re.search(r'entry-summary[\s\S]{0,6000}', html, flags=re.I)
    if m:
        summary = m.group(0)
    blob = summary or html[:12000]
    if re.search(r'out-of-stock|outofstock|اتمام موجودی|ناموجود', blob, flags=re.I):
        if not re.search(r'in-stock|instock|افزودن به سبد', blob, flags=re.I):
            return True
    # JSON-LD OutOfStock without InStock
    if re.search(r'schema\.org/OutOfStock', html) and not re.search(
        r'schema\.org/InStock', html
    ):
        return True
    return False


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
        if len(products) >= 20:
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
            if len(products) >= 20:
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


def _as_wp_product(item: dict) -> dict:
    """Normalize WC Store API / WP REST product into scraper shape."""
    title = item.get('name') or (item.get('title') or {}).get('rendered') or ''
    if isinstance(item.get('title'), str):
        title = item['title']
    return {
        'id': item.get('id'),
        'link': item.get('permalink') or item.get('link') or '',
        'title': {'rendered': title},
    }


def search_store(
    store_id: str,
    query: str,
    per_page: int = 20,
    cfg: dict | None = None,
) -> list[dict]:
    if cfg is None:
        from .store_config import get_store_config

        cfg = get_store_config(store_id)
    if not cfg:
        return []
    api = cfg.get('api') or ''
    store_api = cfg.get('store_api')

    if store_api:
        try:
            data = fetch_json(f'{store_api}?search={quote(query)}&per_page={per_page}')
            if isinstance(data, list) and data:
                return [_as_wp_product(p) for p in data if isinstance(p, dict)]
        except Exception:
            pass

    url = f'{api}?search={quote(query)}&per_page={per_page}'
    try:
        data = fetch_json(url)
        if isinstance(data, list) and data:
            return data
    except Exception:
        pass

    try:
        soft = re.sub(r"[&':]", ' ', query).strip()
        data = fetch_json(f'{api}?search={quote(soft)}&per_page={per_page}')
        if isinstance(data, list) and data:
            return data
    except Exception:
        pass

    # Some shops expose a broken/empty WP product route — fall back to HTML search.
    origin = cfg.get('origin') or (re.sub(r'/wp-json/.*$', '', api) if api else '')
    if not origin:
        return []
    return search_store_html(origin, query)


def enrich_via_store_api(
    store_id: str,
    product_id: Any,
    cfg: dict | None = None,
    *,
    product_title: str = '',
    game=None,
) -> list[dict]:
    """Resolve capacity+price from WooCommerce Store API variations."""
    if cfg is None:
        from .store_config import get_store_config

        cfg = get_store_config(store_id) or {}
    store_api = cfg.get('store_api')
    if not store_api or not product_id or not str(product_id).isdigit():
        return []
    # Gate: only legal-account product titles (caller should already enforce).
    api_title = (product_title or '').strip()
    try:
        p = fetch_json(f'{store_api}/{product_id}')
        if not api_title:
            api_title = strip_tags(p.get('name') or '')
        if api_title and not is_legal_account_title(api_title):
            return []
        out: list[dict] = []
        for v in p.get('variations') or []:
            detail = fetch_json(f"{store_api}/{v['id']}")
            polite_pause(0.55)
            if not detail.get('is_in_stock'):
                continue
            attr_val = ' '.join(
                str(a.get('value', '')) for a in (v.get('attributes') or [])
            )
            if RENTAL_ATTR.search(attr_val):
                continue
            if game is not None and console_mismatch(
                game, api_title, extra=attr_val
            ):
                continue
            # Capacity last: only after stock + price are known.
            price = int(detail.get('prices', {}).get('price') or 0)
            # Store API often returns minor units (rials) — normalize to toman
            if price >= 1_000_000 and price % 10 == 0 and price > MAX_PRICE:
                price = price // 10
            if not price or price < MIN_PRICE or price > MAX_PRICE:
                continue
            cap = parse_capacity(attr_val)
            if not cap:
                continue
            out.append({'capacity': cap, 'price': price, 'in_stock': True})
        # Simple product (no variations) — require explicit capacity, never invent 3.
        if not out and p.get('is_in_stock') and not (p.get('variations') or []):
            price = int(p.get('prices', {}).get('price') or 0)
            if price >= 1_000_000 and price % 10 == 0 and price > MAX_PRICE:
                price = price // 10
            title = api_title or p.get('name') or ''
            if not is_legal_account_title(title):
                return []
            if MIN_PRICE <= price <= MAX_PRICE:
                cap = parse_capacity(title) or parse_capacity_from_title(title)
                if cap:
                    out.append({'capacity': cap, 'price': price, 'in_stock': True})
        return out
    except Exception:
        return []


def enrich_nakhl_via_store_api(product_id: Any) -> list[dict]:
    return enrich_via_store_api('nakhlmarket', product_id)


def product_id_from_html(html: str) -> str | None:
    patterns = (
        r'data-product_id=["\']?(\d+)',
        r'"product_id"\s*:\s*(\d+)',
        r'postid-(\d+)',
    )
    for pat in patterns:
        m = re.search(pat, html, flags=re.I)
        if m:
            return m.group(1)
    return None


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
        # Rental-only rows (اجاره ۱۰ روزه). Do not run REJECT_TITLE here:
        # HalaGame puts «کنسول PS5» on every capacity attr; that is the
        # platform, not a console-hardware SKU.
        if RENTAL_ATTR.search(attrs):
            continue
        # Price before capacity (skip unsellable / unpriced rows first).
        price = int(v.get('display_price') or v.get('price') or 0)
        if not price or price < 80_000 or price > 25_000_000 or not in_stock:
            continue
        cap = parse_capacity(attrs)
        if not cap:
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
