"""Orchestrate scraping games × stores into offer dicts."""
from __future__ import annotations

import logging
import re
from typing import Any, Callable

from .capacity import parse_capacity_from_title
from .http import fetch_text, sleep
from .matching import build_queries, is_legal_account_title, score_product
from .stores import (
    STORE_CONFIG,
    collect_capacity_offers,
    enrich_via_store_api,
    extract_simple_price,
    is_out_of_stock_page,
    product_id_from_html,
    search_store,
)

logger = logging.getLogger(__name__)

JUNK_TITLE = re.compile(
    r'کنسول|باندل|اسکین|برچسب|هدست|دسته|شاسی|ایکس باکس وان|ترابایت \||pro \||'
    r'دیسک|کارت\s*دانلود|اجاره|نینتندو|پک\s*بازی',
    re.I,
)

# Shared legal-account price band (toman)
MIN_PRICE = 80_000
MAX_PRICE = 12_000_000


def clean_offers(offers: list[dict]) -> list[dict]:
    cleaned = []
    for o in offers:
        title = o.get('product_title') or ''
        if JUNK_TITLE.search(title):
            continue
        price = int(o.get('price') or 0)
        if price > MAX_PRICE or price < MIN_PRICE:
            continue
        cap = o.get('capacity')
        if cap not in (1, 2, 3):
            continue
        cleaned.append(o)
    return cleaned


def _product_link(product: dict) -> str:
    return (product.get('link') or '').split('?')[0]


def _collect_candidates(game, store_id: str, emit: Callable[[str], None]) -> list[dict]:
    """All legal-account product candidates for a game×store (multi capacity pages)."""
    queries = build_queries(game)
    by_link: dict[str, dict[str, Any]] = {}

    for q in queries:
        try:
            products = search_store(store_id, q)
        except Exception as e:
            emit(f'  ! {store_id} search: {e}')
            sleep(400)
            continue
        sleep(280)

        for p in products:
            meta = score_product(p, game)
            if not meta.get('legal'):
                continue
            if meta['score'] < 12 or (meta.get('coverage') or 0) < 0.6:
                continue
            link = _product_link(p)
            if not link:
                continue
            prev = by_link.get(link)
            if not prev or meta['score'] > prev['meta']['score']:
                by_link[link] = {'product': p, 'meta': meta}

        # enough high-quality hits — still keep scanning other queries for other capacities
        if len(by_link) >= 6:
            break

    return sorted(by_link.values(), key=lambda x: -x['meta']['score'])


def resolve_offers_for_game(
    game,
    store_ids: list[str],
    log: Callable[[str], None] | None = None,
) -> list[dict]:
    emit = log or (lambda msg: logger.info(msg))
    offers: list[dict] = []

    for store_id in store_ids:
        if store_id not in STORE_CONFIG:
            continue

        candidates = _collect_candidates(game, store_id, emit)
        if not candidates:
            emit(f'  - {store_id}: no legal-account match')
            continue

        by_cap: dict[int, dict] = {}

        for cand in candidates:
            meta = cand['meta']
            product = cand['product']
            link = _product_link(product)
            try:
                html = fetch_text(link)
            except Exception as e:
                emit(f'  ! {store_id} page: {e}')
                continue
            sleep(250)

            if is_out_of_stock_page(html):
                emit(f"  - {store_id}: out of stock @ {meta['title']}")
                continue

            found = collect_capacity_offers(
                game_id=game.id,
                store_id=store_id,
                link=link,
                title=meta['title'],
                html=html,
            )

            if not found and STORE_CONFIG.get(store_id, {}).get('store_api'):
                pid = product.get('id')
                if not (pid and str(pid).isdigit()):
                    pid = product_id_from_html(html)
                api_offers = enrich_via_store_api(store_id, pid)
                found = [
                    {
                        'game_id': game.id,
                        'store_id': store_id,
                        'capacity': o['capacity'],
                        'price': o['price'],
                        'in_stock': True,
                        'product_url': link[:500],
                        'product_title': meta['title'][:512],
                    }
                    for o in api_offers
                ]

            if not found:
                # Simple product: capacity from title, else c3 for clear legal-account SKUs
                title_cap = parse_capacity_from_title(meta['title'])
                price = extract_simple_price(html)
                if (
                    not title_cap
                    and price
                    and is_legal_account_title(meta['title'])
                ):
                    title_cap = 3
                if title_cap and price:
                    found = [
                        {
                            'game_id': game.id,
                            'store_id': store_id,
                            'capacity': title_cap,
                            'price': price,
                            'in_stock': True,
                            'product_url': link[:500],
                            'product_title': meta['title'][:512],
                        }
                    ]
                else:
                    emit(
                        f"  - {store_id}: skip no capacity/price @ {meta['title']} "
                        f"(cap={title_cap}, price={price})"
                    )
                    continue

            for o in found:
                cap = o['capacity']
                prev = by_cap.get(cap)
                if not prev or o['price'] < prev['price']:
                    by_cap[cap] = o

        if by_cap:
            offers.extend(by_cap.values())
            caps = ','.join(f'c{c}={by_cap[c]["price"]}' for c in sorted(by_cap.keys()))
            emit(f'  ✓ {store_id}: {caps}')
        else:
            emit(f'  - {store_id}: matched pages but no sellable capacity')

    return offers


def scrape_all(
    games,
    store_ids: list[str],
    log: Callable[[str], None] | None = None,
) -> list[dict]:
    emit = log or (lambda msg: logger.info(msg))
    all_offers: list[dict] = []
    emit(f'Syncing {len(games)} games × {len(store_ids)} stores...')
    for game in games:
        emit(f'\n→ {game.id} | {game.title}')
        try:
            all_offers.extend(
                resolve_offers_for_game(game, store_ids, log=emit)
            )
        except Exception as e:
            emit(f'  !! {e}')
    cleaned = clean_offers(all_offers)
    emit(f'\nCleaned {len(all_offers)} → {len(cleaned)} offers')
    return cleaned
