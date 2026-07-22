"""Orchestrate scraping games × stores into offer dicts."""
from __future__ import annotations

import logging
import re
from typing import Any, Callable

from .capacity import parse_capacity_from_title
from .http import fetch_text, sleep
from .matching import build_queries, score_product
from .stores import (
    STORE_CONFIG,
    collect_capacity_offers,
    enrich_nakhl_via_store_api,
    extract_simple_price,
    is_out_of_stock_page,
    search_store,
)

logger = logging.getLogger(__name__)

JUNK_TITLE = re.compile(
    r'کنسول|باندل|اسکین|برچسب|هدست|دسته|شاسی|ایکس باکس وان|ترابایت \||pro \|',
    re.I,
)


def clean_offers(offers: list[dict]) -> list[dict]:
    cleaned = []
    for o in offers:
        title = o.get('product_title') or ''
        if JUNK_TITLE.search(title):
            continue
        price = int(o.get('price') or 0)
        if price > 25_000_000 or price < 80_000:
            continue
        cleaned.append(o)
    return cleaned


def resolve_offers_for_game(
    game,
    store_ids: list[str],
    log: Callable[[str], None] | None = None,
) -> list[dict]:
    emit = log or (lambda msg: logger.info(msg))
    offers: list[dict] = []
    queries = build_queries(game)

    for store_id in store_ids:
        if store_id not in STORE_CONFIG:
            continue

        best = None
        best_meta: dict[str, Any] = {'score': -999, 'coverage': 0.0, 'title': ''}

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
                if meta['score'] > best_meta['score']:
                    best_meta = meta
                    best = p
            if best_meta['score'] >= 18:
                break

        if (
            not best
            or best_meta['score'] < 10
            or (best_meta.get('coverage') or 0) < 0.6
        ):
            emit(
                f"  - {store_id}: skip (score={best_meta['score']}, "
                f"cov={(best_meta.get('coverage') or 0):.2f}) {best_meta.get('title') or ''}"
            )
            continue

        link = best.get('link') or ''
        if not link:
            emit(f'  - {store_id}: no product link')
            continue

        try:
            html = fetch_text(link)
        except Exception as e:
            emit(f'  ! {store_id} page: {e}')
            continue
        sleep(250)

        if is_out_of_stock_page(html):
            emit(f"  - {store_id}: out of stock @ {best_meta['title']}")
            continue

        found = collect_capacity_offers(
            game_id=game.id,
            store_id=store_id,
            link=link,
            title=best_meta['title'],
            html=html,
        )

        if not found and store_id == 'nakhlmarket':
            api_offers = enrich_nakhl_via_store_api(best.get('id'))
            found = [
                {
                    'game_id': game.id,
                    'store_id': store_id,
                    'capacity': o['capacity'],
                    'price': o['price'],
                    'in_stock': True,
                    'product_url': link[:500],
                    'product_title': best_meta['title'][:512],
                }
                for o in api_offers
            ]

        by_cap: dict[int, dict] = {}
        for o in found:
            cap = o['capacity']
            prev = by_cap.get(cap)
            if not prev or o['price'] < prev['price']:
                by_cap[cap] = o

        if by_cap:
            offers.extend(by_cap.values())
            caps = ','.join(f'c{c}' for c in sorted(by_cap.keys()))
            emit(f"  ✓ {store_id}: {caps} @ {best_meta['title']}")
            continue

        price = extract_simple_price(html)
        if not price:
            emit(f"  - {store_id}: matched but no price @ {best_meta['title']}")
            continue
        title_cap = parse_capacity_from_title(best_meta['title']) or 3
        offers.append(
            {
                'game_id': game.id,
                'store_id': store_id,
                'capacity': title_cap,
                'price': price,
                'in_stock': True,
                'product_url': link[:500],
                'product_title': best_meta['title'][:512],
            }
        )
        emit(f"  ✓ {store_id}: simple/c{title_cap} {price} @ {best_meta['title']}")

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
