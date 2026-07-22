"""Shared sync entrypoint used by management command and admin API."""
from __future__ import annotations

from django.db import transaction
from django.utils import timezone

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, SyncMeta
from apps.marketplace.scraper import scrape_all


def run_sync_store_offers(
    *,
    game_id: str | None = None,
    store_id: str | None = None,
    dry_run: bool = False,
    log=None,
) -> dict:
    emit = log or (lambda msg: None)

    games = Game.objects.all().order_by('title')
    if game_id:
        games = games.filter(id=game_id)
        if not games.exists():
            raise ValueError(f'Game not found: {game_id}')

    stores = Store.objects.filter(is_active=True).order_by('id')
    if store_id:
        stores = stores.filter(id=store_id)
        if not stores.exists():
            raise ValueError(f'Store not found / inactive: {store_id}')

    store_ids = list(stores.values_list('id', flat=True))
    game_list = list(games)
    offers = scrape_all(game_list, store_ids, log=emit)
    now = timezone.now()

    if dry_run:
        return {
            'offer_count': len(offers),
            'upserted': 0,
            'deleted': 0,
            'skipped_capacity': 0,
            'dry_run': True,
            'synced_at': now.isoformat(),
        }

    capacity_ids = set(Capacity.objects.values_list('id', flat=True))
    kept_keys: set[tuple[str, str, int]] = set()
    upserted = 0
    skipped_cap = 0

    with transaction.atomic():
        for row in offers:
            cap = int(row['capacity'])
            if cap not in capacity_ids:
                skipped_cap += 1
                continue
            key = (row['game_id'], row['store_id'], cap)
            kept_keys.add(key)
            Offer.objects.update_or_create(
                game_id=row['game_id'],
                store_id=row['store_id'],
                capacity_id=cap,
                defaults={
                    'price': int(row['price']),
                    'in_stock': True,
                    'product_url': row.get('product_url') or '',
                    'product_title': row.get('product_title') or '',
                    'synced_at': now,
                },
            )
            upserted += 1

        qs = Offer.objects.filter(
            game_id__in=[g.id for g in game_list],
            store_id__in=store_ids,
        )
        deleted = 0
        for offer in qs:
            key = (offer.game_id, offer.store_id, offer.capacity_id)
            if key not in kept_keys:
                offer.delete()
                deleted += 1

        total = Offer.objects.filter(in_stock=True).count()
        SyncMeta.objects.update_or_create(
            key='offers',
            defaults={
                'synced_at': now,
                'offer_count': total,
                'note': 'sync_store_offers',
            },
        )

    return {
        'offer_count': total,
        'upserted': upserted,
        'deleted': deleted,
        'skipped_capacity': skipped_cap,
        'dry_run': False,
        'synced_at': now.isoformat(),
    }
