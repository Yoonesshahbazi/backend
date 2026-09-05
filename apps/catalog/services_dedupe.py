"""Collapse catalog Game rows that are the same title after fold_for_catalog()."""
from __future__ import annotations

import logging
import re
from collections import defaultdict

from django.db import transaction

from apps.catalog.launch_games import LAUNCH_GAME_IDS
from apps.catalog.models import Game
from apps.marketplace.scraper.matching import fold_for_catalog, version_mismatch

logger = logging.getLogger(__name__)

_SUFFIX_RE = re.compile(r'-\d+$')
_LAUNCH_IDS = frozenset(LAUNCH_GAME_IDS)

# Known discovery slugs that must collapse onto SEO/hub rows.
FORCED_CANONICAL_GAME_IDS: dict[str, str] = {
    'ps-fc27-standard-edition': 'ps-ea-fc-27',
    'ps-fc27-ultimate-edition': 'ps-ea-fc-27',
    'ps-fc-27-standard-edition': 'ps-ea-fc-27',
    'ps-fc-27-ultimate-edition': 'ps-ea-fc-27',
    'ps-ea-fc-27-standard-edition': 'ps-ea-fc-27',
    'ps-ea-fc-27-ultimate-edition': 'ps-ea-fc-27',
    'ps-ea-fc-27-ultimate': 'ps-ea-fc-27',
    'ps-ea-sports-fc-27-ultimate-edition': 'ps-ea-fc-27',
    'ps-ea-sports-fc-27-ultimate-plus-edition': 'ps-ea-fc-27',
    'ps-fc-27': 'ps-ea-fc-27',
}


def catalog_fold_key(game: Game) -> str:
    return f'{game.console}:{fold_for_catalog(game.title)}'


def pick_canonical_game(games: list[Game]) -> Game:
    """Prefer launch hubs, then unsuffixed slug, then more stock."""

    def score(g: Game) -> tuple:
        launch = 0 if g.id in _LAUNCH_IDS else 1
        forced_alias = 1 if g.id in FORCED_CANONICAL_GAME_IDS else 0
        suffixed = 1 if _SUFFIX_RE.search(g.id or '') else 0
        in_stock = sum(1 for o in g.offers.all() if o.in_stock)
        has_cover = 0 if (g.cover or '').strip() else 1
        return (
            launch,
            forced_alias,
            suffixed,
            -in_stock,
            has_cover,
            len(g.id or ''),
            g.id,
        )

    return sorted(games, key=score)[0]


def _better_offer(a, b):
    """Keep the listing that is in stock, else the newer sync, else cheaper."""
    if bool(a.in_stock) != bool(b.in_stock):
        return a if a.in_stock else b
    a_ts = a.synced_at.timestamp() if a.synced_at else 0
    b_ts = b.synced_at.timestamp() if b.synced_at else 0
    if a_ts != b_ts:
        return a if a_ts >= b_ts else b
    return a if int(a.price or 0) <= int(b.price or 0) else b


def _reassign_fk(model, dup: Game, keeper: Game, field: str = 'game') -> int:
    qs = model.objects.filter(**{field: dup})
    n = qs.count()
    if n:
        qs.update(**{field: keeper})
    return n


def _merge_pair(keeper: Game, dup: Game) -> dict:
    from apps.marketplace.models import Offer, OutboundClick, StoreGame
    from apps.orders.models import OrderItem
    from apps.reviews.models import StoreReview

    stats = {
        'keeper': keeper.id,
        'removed': dup.id,
        'offers_moved': 0,
        'offers_dropped': 0,
        'order_items': 0,
        'reviews': 0,
        'clicks': 0,
    }

    if not (keeper.cover or '').strip() and (dup.cover or '').strip():
        keeper.cover = dup.cover
        keeper.save(update_fields=['cover', 'updated_at'])
    if (not (keeper.description or '').strip() or 'کشف‌شده از فروشگاه' in (keeper.description or '')) and (
        dup.description or ''
    ).strip() and 'کشف‌شده از فروشگاه' not in (dup.description or ''):
        keeper.description = dup.description
        keeper.save(update_fields=['description', 'updated_at'])

    stats['order_items'] = _reassign_fk(OrderItem, dup, keeper)
    stats['reviews'] = _reassign_fk(StoreReview, dup, keeper)
    stats['clicks'] = _reassign_fk(OutboundClick, dup, keeper)

    for sg in list(StoreGame.objects.filter(game=dup).select_related('store')):
        keeper_sg, _ = StoreGame.objects.get_or_create(
            store=sg.store,
            game=keeper,
            defaults={'is_active': sg.is_active},
        )
        if sg.is_active and not keeper_sg.is_active:
            keeper_sg.is_active = True
            keeper_sg.save(update_fields=['is_active', 'updated_at'])
        for offer in list(sg.capacities.all()):
            conflict = Offer.objects.filter(
                game=keeper,
                store=sg.store,
                capacity_id=offer.capacity_id,
            ).exclude(pk=offer.pk).first()
            if conflict:
                winner = _better_offer(conflict, offer)
                if winner.pk == offer.pk:
                    conflict.delete()
                    offer.store_game = keeper_sg
                    offer.game = keeper
                    offer.save()
                    stats['offers_moved'] += 1
                else:
                    offer.delete()
                    stats['offers_dropped'] += 1
            else:
                offer.store_game = keeper_sg
                offer.game = keeper
                offer.save()
                stats['offers_moved'] += 1
        sg.delete()

    dup.delete()
    return stats


def merge_duplicate_catalog_games(*, apply: bool = True) -> list[dict]:
    """
    Merge Game rows that fold to the same console+title (Yōtei / Yotei,
    FC27 Standard / EA Sports FC 27).

    Skips pairs that fail version_mismatch (different sequels).
    Also merges FORCED_CANONICAL_GAME_IDS aliases onto hub rows.
    """
    groups: dict[str, list[Game]] = defaultdict(list)
    games = list(Game.objects.all().prefetch_related('offers'))
    by_id = {g.id: g for g in games}
    for game in games:
        groups[catalog_fold_key(game)].append(game)

    planned: list[dict] = []
    seen_pairs: set[tuple[str, str]] = set()

    def _plan(keeper: Game, dup: Game, key: str) -> None:
        pair = (keeper.id, dup.id)
        if pair in seen_pairs or keeper.id == dup.id:
            return
        if version_mismatch(keeper.title, dup.title):
            return
        seen_pairs.add(pair)
        planned.append(
            {
                'key': key,
                'keeper': keeper.id,
                'removed': dup.id,
                'keeper_title': keeper.title,
                'removed_title': dup.title,
            }
        )

    for key, rows in groups.items():
        if len(rows) < 2:
            continue
        skip = False
        for i, a in enumerate(rows):
            for b in rows[i + 1 :]:
                if version_mismatch(a.title, b.title):
                    skip = True
                    break
            if skip:
                break
        if skip:
            continue
        keeper = pick_canonical_game(rows)
        for dup in rows:
            if dup.id == keeper.id:
                continue
            _plan(keeper, dup, key)

    for alias_id, keeper_id in FORCED_CANONICAL_GAME_IDS.items():
        keeper = by_id.get(keeper_id)
        dup = by_id.get(alias_id)
        if keeper and dup:
            _plan(keeper, dup, f'forced:{alias_id}')

    if not apply:
        return planned

    merged: list[dict] = []
    for item in planned:
        keeper = Game.objects.filter(pk=item['keeper']).first()
        dup = Game.objects.filter(pk=item['removed']).first()
        if not keeper or not dup:
            continue
        with transaction.atomic():
            stats = _merge_pair(keeper, dup)
        logger.info(
            'Merged duplicate catalog game %s → %s',
            stats['removed'],
            stats['keeper'],
        )
        merged.append({**item, **stats})
    return merged
