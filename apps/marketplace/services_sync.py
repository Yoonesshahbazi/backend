"""Shared sync entrypoint used by management command and admin API."""
from __future__ import annotations

from django.db import close_old_connections, connection, transaction
from django.db.models import Exists, OuterRef
from django.utils import timezone

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame, SyncMeta
from apps.marketplace.scraper import scrape_all
from apps.marketplace.scraper.discovery import discover_new_games


def run_sync_store_offers(
    *,
    game_id: str | None = None,
    store_id: str | None = None,
    dry_run: bool = False,
    discover: bool = True,
    missing_only: bool = False,
    log=None,
) -> dict:
    emit = log or (lambda msg: None)

    # اسکلت: فقط فروشگاه‌های فعالِ عضو کراولر
    stores = Store.objects.filter(is_active=True, crawler_enabled=True).order_by('id')
    if store_id:
        stores = Store.objects.filter(id=store_id, is_active=True)
        if not stores.exists():
            raise ValueError(f'Store not found / inactive: {store_id}')

    store_ids = list(stores.values_list('id', flat=True))

    discovered = 0
    if discover and not game_id and not dry_run and not missing_only:
        new_games = discover_new_games(store_ids=store_ids, log=emit)
        discovered = len(new_games)
        close_old_connections()

    games = Game.objects.all().order_by('title')
    if game_id:
        games = games.filter(id=game_id)
        if not games.exists():
            raise ValueError(f'Game not found: {game_id}')
    elif missing_only:
        in_stock = Offer.objects.filter(game_id=OuterRef('pk'), in_stock=True)
        games = games.annotate(_has_stock=Exists(in_stock)).filter(_has_stock=False)
        emit(f'Missing-only sync: {games.count()} games without in-stock offers')

    game_list = list(games)
    # Long HTTP crawl — drop DB sockets so proxies don't kill idle connections.
    connection.close()
    offers = scrape_all(game_list, store_ids, log=emit)
    close_old_connections()
    now = timezone.now()

    if dry_run:
        return {
            'offer_count': len(offers),
            'upserted': 0,
            'deleted': 0,
            'skipped_capacity': 0,
            'discovered': discovered,
            'dry_run': True,
            'synced_at': now.isoformat(),
        }

    close_old_connections()
    capacity_ids = set(Capacity.objects.values_list('id', flat=True))
    kept_keys: set[tuple[str, str, int]] = set()
    upserted = 0
    skipped_cap = 0

    def _persist():
        nonlocal upserted, skipped_cap
        upserted = 0
        skipped_cap = 0
        kept_keys.clear()
        with transaction.atomic():
            for row in offers:
                cap = int(row['capacity'])
                if cap not in capacity_ids:
                    skipped_cap += 1
                    continue
                key = (row['game_id'], row['store_id'], cap)
                kept_keys.add(key)
                store_game, _ = StoreGame.objects.get_or_create(
                    store_id=row['store_id'],
                    game_id=row['game_id'],
                    defaults={'is_active': True},
                )
                if not store_game.is_active:
                    store_game.is_active = True
                    store_game.save(update_fields=['is_active', 'updated_at'])
                Offer.objects.update_or_create(
                    store_game=store_game,
                    capacity_id=cap,
                    defaults={
                        'game_id': row['game_id'],
                        'store_id': row['store_id'],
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
            deleted_local = 0
            for offer in qs:
                key = (offer.game_id, offer.store_id, offer.capacity_id)
                if key not in kept_keys:
                    offer.delete()
                    deleted_local += 1

            total_local = Offer.objects.filter(in_stock=True).count()
            SyncMeta.objects.update_or_create(
                key='offers',
                defaults={
                    'synced_at': now,
                    'offer_count': total_local,
                    'note': f'sync_store_offers discovered={discovered}',
                },
            )
            Store.objects.filter(id__in=store_ids).update(last_synced_at=now)
            return deleted_local, total_local

    try:
        deleted, total = _persist()
    except Exception:
        close_old_connections()
        deleted, total = _persist()

    return {
        'offer_count': total,
        'upserted': upserted,
        'deleted': deleted,
        'skipped_capacity': skipped_cap,
        'discovered': discovered,
        'dry_run': False,
        'synced_at': now.isoformat(),
    }


def games_with_stock_offers():
    """Public catalog: only games that currently have at least one in-stock offer."""
    stock = Offer.objects.filter(game_id=OuterRef('pk'), in_stock=True)
    return Game.objects.annotate(has_stock=Exists(stock)).filter(has_stock=True)
