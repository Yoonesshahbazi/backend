"""Orchestrate scraping games × stores into offer dicts."""
from __future__ import annotations

import logging
import re
from collections import defaultdict
from datetime import timedelta
from typing import Any, Callable

from django.utils import timezone

from apps.marketplace.models import Offer

from .capacity import parse_capacity_from_title
from .constants import MAX_PRICE, MIN_PRICE
from .http import fetch_text
from .matching import (
    REJECT_TITLE,
    build_queries,
    console_mismatch,
    is_account_search_title,
    is_legal_account_title,
    score_product,
    strip_tags,
    version_mismatch,
)
from .store_config import filter_online_store_ids, get_store_config
from .stores import (
    collect_capacity_offers,
    enrich_via_store_api,
    extract_simple_price,
    is_out_of_stock_page,
    product_id_from_html,
    search_store,
)
from .throttle import polite_pause

logger = logging.getLogger(__name__)

# Keep in sync with matching.REJECT_TITLE themes (physical / collectible noise).
JUNK_TITLE = re.compile(
    r'کنسول|باندل|اسکین|برچسب|هدست|دسته|شاسی|ایکس باکس وان|ترابایت \||pro \||'
    r'دیسک|کارت\s*دانلود|اجاره|نینتندو|پک\s*بازی|'
    r'steel\s*book|steelbook|استیل\s*بوک|استیلبوک|'
    r'فیگور|جعبه\s*فیزیکی|نسخه\s*فیزیکی|بلوری|blu-?ray|'
    r'گیفت\s*کارت|gift\s*card|کد\s*بازی|آرت\s*بوک|'
    r'definitive\s*edition\s*upgrade|upgrade\s*(?:pack|kit)|'
    r'\bupgrade\b.{0,32}\b(?:full\s*)?dlc\b',
    re.I,
)

# Re-export for callers / tests
__all__ = [
    'MIN_PRICE',
    'MAX_PRICE',
    'clean_offers',
    'resolve_offers_for_game',
    'scrape_all',
]


def clean_offers(offers: list[dict]) -> list[dict]:
    cleaned = []
    for o in offers:
        title = o.get('product_title') or ''
        if JUNK_TITLE.search(title) or REJECT_TITLE.search(title):
            continue
        if not is_legal_account_title(title):
            continue
        price = int(o.get('price') or 0)
        if price > MAX_PRICE or price < MIN_PRICE:
            continue
        cap = o.get('capacity')
        if cap not in (1, 2, 3):
            continue
        cleaned.append(o)

    # Keep cheapest in-stock row per store × capacity (std vs ultimate, etc.)
    best: dict[tuple[str, int], dict] = {}
    for o in cleaned:
        key = (str(o.get('store_id') or ''), int(o['capacity']))
        prev = best.get(key)
        if prev is None or int(o['price']) < int(prev['price']):
            best[key] = o
    return list(best.values())


def _product_link(product: dict) -> str:
    return (product.get('link') or '').split('?')[0]


def _document_title(html: str) -> str:
    m = re.search(r'<title[^>]*>(.*?)</title>', html, re.I | re.S)
    if not m:
        return ''
    return strip_tags(m.group(1)).strip()[:512]


def _title_from_html(html: str) -> str:
    m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.I | re.S)
    if m:
        t = strip_tags(m.group(1)).strip()
        if t:
            return t[:512]
    doc = _document_title(html)
    if doc:
        t = re.split(r'\s*[|\-–]\s*', doc)[0].strip()
        if t:
            return t[:512]
    return ''


def _known_urls_for_game(
    game_id: str, store_ids: list[str]
) -> dict[str, list[tuple[str, str]]]:
    """store_id -> [(url, product_title), ...]

    Skip sticky URLs whose stored title already fails version/console match.
    """
    from apps.catalog.models import Game

    game = (
        Game.objects.filter(pk=game_id)
        .only('id', 'title', 'console', 'platforms')
        .first()
    )
    rows = (
        Offer.objects.filter(game_id=game_id, store_id__in=store_ids)
        .exclude(product_url='')
        .values_list('store_id', 'product_url', 'product_title')
    )
    out: dict[str, list[tuple[str, str]]] = defaultdict(list)
    seen: dict[str, set[str]] = defaultdict(set)
    for sid, url, title in rows:
        u = (url or '').split('?')[0].strip()
        if not u or u in seen[sid]:
            continue
        known_title = (title or '')[:512]
        if game and known_title:
            if version_mismatch(game.title, known_title) or console_mismatch(
                game, known_title
            ):
                continue
        seen[sid].add(u)
        out[sid].append((u, known_title))
    return out


def fresh_store_ids_for_game(
    game_id: str,
    store_ids: list[str],
    *,
    hours: float,
) -> set[str]:
    """Stores whose known offers for this game were synced within `hours`."""
    if not hours or hours <= 0:
        return set()
    cutoff = timezone.now() - timedelta(hours=hours)
    fresh: set[str] = set()
    for sid in store_ids:
        latest = (
            Offer.objects.filter(game_id=game_id, store_id=sid)
            .exclude(product_url='')
            .order_by('-synced_at')
            .values_list('synced_at', flat=True)
            .first()
        )
        if latest and latest >= cutoff:
            fresh.add(sid)
    return fresh


def _offers_from_page(
    *,
    game,
    store_id: str,
    link: str,
    title: str,
    html: str,
    product: dict | None,
    cfg: dict,
    emit: Callable[[str], None],
) -> list[dict]:
    """
    Parse one product HTML page into capacity offers.

    Order (hard):
      1) اکانت قانونی (reject steelbook / physical / misc)
      2) نوع کنسول (PS4/PS5/Xbox Series X|S) when explicit — via score_product
      3) نام بازی
      4) فرانچایز / نسخه (2Kyy, MW sequels, Cold War≠BO7, …)
      5) موجودی
      6) قیمت
      7) ظرفیت (last — never invent capacity)
    """
    live = _title_from_html(html)
    page_title = (live or title or '').strip()
    if not page_title:
        emit(f'  - {store_id}: empty page title @ {link}')
        return []

    # 1) Legal account on live H1 and/or <title> — not body spam, not stale DB title.
    # Some shops put «اکانت قانونی» only in <title> while H1 is «اکانت بازی …».
    legal_src = ' '.join(part for part in (live, _document_title(html)) if part) or page_title
    if not is_legal_account_title(legal_src):
        emit(f'  - {store_id}: not legal-account @ {page_title[:80]}')
        return []

    # 2–4) Console + game name + franchise/version (hard rejects inside score_product).
    # Legal already gated on H1+<title>; H1 may omit «قانونی».
    meta = score_product({'title': page_title, 'name': page_title}, game)
    if meta.get('reject_reason'):
        reason = meta['reject_reason']
        kind = (
            'console mismatch'
            if str(reason).startswith('console_')
            else 'version mismatch'
        )
        emit(f'  - {store_id}: {kind} @ {page_title[:80]} ({reason})')
        return []
    if meta['score'] < 12 or (meta.get('coverage') or 0) < 0.5:
        emit(f'  - {store_id}: weak game match @ {page_title[:80]}')
        return []

    # 5) Stock
    if is_out_of_stock_page(html):
        emit(f'  - {store_id}: out of stock @ {page_title[:80]}')
        return []

    game_id = game.id
    # 6–7) Price then capacity from HTML variations
    found = collect_capacity_offers(
        game_id=game_id,
        store_id=store_id,
        link=link,
        title=page_title,
        html=html,
    )

    if not found and cfg.get('store_api'):
        pid = (product or {}).get('id') if product else None
        if not (pid and str(pid).isdigit()):
            pid = product_id_from_html(html)
        api_offers = enrich_via_store_api(
            store_id, pid, cfg=cfg, product_title=page_title, game=game
        )
        found = [
            {
                'game_id': game_id,
                'store_id': store_id,
                'capacity': o['capacity'],
                'price': o['price'],
                'in_stock': True,
                'product_url': link[:500],
                'product_title': page_title[:512],
            }
            for o in api_offers
        ]

    if not found:
        # Simple product: require explicit capacity signal — never default to 3.
        title_cap = parse_capacity_from_title(page_title)
        price = extract_simple_price(html)
        if title_cap and price:
            found = [
                {
                    'game_id': game_id,
                    'store_id': store_id,
                    'capacity': title_cap,
                    'price': price,
                    'in_stock': True,
                    'product_url': link[:500],
                    'product_title': page_title[:512],
                }
            ]
        else:
            emit(
                f'  - {store_id}: skip no capacity/price @ {page_title[:80]} '
                f'(cap={title_cap}, price={price})'
            )
    return found


def _refresh_from_known_urls(
    game,
    store_id: str,
    url_rows: list[tuple[str, str]],
    emit: Callable[[str], None],
    cfg: dict,
) -> tuple[list[dict] | None, bool]:
    """
    Returns (offers_or_none, pages_loaded).
    - offers list (maybe empty) + pages_loaded=True → conclusive URL path
    - None + pages_loaded=False → all fetches failed (try search)
    """
    by_cap: dict[int, dict] = {}
    pages_loaded = 0
    fetch_fail = 0

    for link, known_title in url_rows[:6]:
        try:
            html = fetch_text(link)
        except Exception as e:
            emit(f'  ! {store_id} url-refresh: {e}')
            fetch_fail += 1
            continue
        pages_loaded += 1
        polite_pause(1.0)
        # Prefer live H1; known_title is only a fallback hint (never bypasses legal).
        live = _title_from_html(html)
        title = live or known_title or game.title
        found = _offers_from_page(
            game=game,
            store_id=store_id,
            link=link,
            title=title,
            html=html,
            product=None,
            cfg=cfg,
            emit=emit,
        )
        for o in found:
            cap = o['capacity']
            prev = by_cap.get(cap)
            if not prev or o['price'] < prev['price']:
                by_cap[cap] = o

    if pages_loaded == 0 and fetch_fail > 0:
        return None, False
    return list(by_cap.values()), pages_loaded > 0


def _collect_candidates(
    game,
    store_id: str,
    emit: Callable[[str], None],
    cfg: dict,
) -> list[dict] | None:
    """
    Legal-account candidates for a game×store.
    Returns None if search failed (network/errors only) — caller must not wipe offers.
    Returns [] if search succeeded but no legal match.
    """
    queries = build_queries(game)
    by_link: dict[str, dict[str, Any]] = {}
    searches_ok = 0
    searches_fail = 0

    for q in queries:
        try:
            products = search_store(store_id, q, cfg=cfg)
            searches_ok += 1
        except Exception as e:
            emit(f'  ! {store_id} search: {e}')
            searches_fail += 1
            polite_pause(1.6)
            continue
        polite_pause(1.15)

        for p in products:
            meta = score_product(p, game)
            if meta.get('reject_reason'):
                continue
            if not is_account_search_title(meta.get('title') or ''):
                continue
            # Stricter bar reduces cross-franchise false positives
            if meta['score'] < 16 or (meta.get('coverage') or 0) < 0.65:
                continue
            link = _product_link(p)
            if not link:
                continue
            prev = by_link.get(link)
            if not prev or meta['score'] > prev['meta']['score']:
                by_link[link] = {'product': p, 'meta': meta}

        if len(by_link) >= 6:
            break

    if searches_ok == 0 and searches_fail > 0:
        return None  # inconclusive — do not delete prior offers

    return sorted(by_link.values(), key=lambda x: -x['meta']['score'])


def _scrape_candidates(
    game,
    store_id: str,
    candidates: list[dict],
    emit: Callable[[str], None],
    cfg: dict,
) -> dict[int, dict]:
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
        polite_pause(1.0)
        found = _offers_from_page(
            game=game,
            store_id=store_id,
            link=link,
            title=meta['title'],
            html=html,
            product=product,
            cfg=cfg,
            emit=emit,
        )
        for o in found:
            cap = o['capacity']
            prev = by_cap.get(cap)
            if not prev or o['price'] < prev['price']:
                by_cap[cap] = o
    return by_cap


def resolve_offers_for_game(
    game,
    store_ids: list[str],
    log: Callable[[str], None] | None = None,
    *,
    skip_fresh_hours: float = 0,
) -> tuple[list[dict], set[str]]:
    """
    Scrape offers for one game.

    URL-first: refresh known product_url rows, fall back to search when needed.
    skip_fresh_hours: skip stores whose offers for this game were synced recently.

    Returns (offers, definitive_store_ids) where definitive_store_ids are stores
    that completed a conclusive scrape (match found, or clean empty). Offers for
    other stores must not be deleted by the upsert step.
    """
    emit = log or (lambda msg: logger.info(msg))
    offers: list[dict] = []
    definitive: set[str] = set()

    # Physical stores never enter the crawl path (partner-managed inventory).
    store_ids = filter_online_store_ids(store_ids)
    if not store_ids:
        return offers, definitive

    known = _known_urls_for_game(game.id, store_ids)
    fresh = fresh_store_ids_for_game(
        game.id, store_ids, hours=skip_fresh_hours
    )

    for store_id in store_ids:
        cfg = get_store_config(store_id)
        if not cfg:
            emit(f'  - {store_id}: no adapter config (skip)')
            continue

        if store_id in fresh:
            emit(f'  · {store_id}: skip fresh (<{skip_fresh_hours:g}h)')
            continue

        by_cap: dict[int, dict] = {}
        used_url_path = False

        url_rows = known.get(store_id) or []
        if url_rows:
            refreshed, pages_ok = _refresh_from_known_urls(
                game, store_id, url_rows, emit, cfg
            )
            if refreshed is not None and pages_ok and refreshed:
                by_cap = {int(o['capacity']): o for o in refreshed}
                used_url_path = True
                emit(f'  · {store_id}: url-refresh hit ({len(by_cap)} caps)')
            elif refreshed is not None and pages_ok and not refreshed:
                emit(f'  · {store_id}: url-refresh empty — fallback search')
            else:
                emit(f'  · {store_id}: url-refresh failed — fallback search')

        if not by_cap:
            candidates = _collect_candidates(game, store_id, emit, cfg)
            if candidates is None:
                emit(f'  - {store_id}: search failed — keeping previous offers')
                continue

            if not candidates:
                emit(f'  - {store_id}: no legal-account match')
                definitive.add(store_id)
                continue

            by_cap = _scrape_candidates(game, store_id, candidates, emit, cfg)
            used_url_path = False

        # Page fetches completed for at least one candidate path → definitive
        definitive.add(store_id)
        if by_cap:
            offers.extend(by_cap.values())
            caps = ','.join(f'c{c}={by_cap[c]["price"]}' for c in sorted(by_cap.keys()))
            via = 'url' if used_url_path else 'search'
            emit(f'  ✓ {store_id}: {caps} ({via})')
        else:
            emit(f'  - {store_id}: matched pages but no sellable capacity')

    return offers, definitive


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
            rows, _ = resolve_offers_for_game(game, store_ids, log=emit)
            all_offers.extend(rows)
        except Exception as e:
            emit(f'  !! {e}')
    cleaned = clean_offers(all_offers)
    emit(f'\nCleaned {len(all_offers)} → {len(cleaned)} offers')
    return cleaned
