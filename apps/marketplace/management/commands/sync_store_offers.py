"""
Sync live store offers into the database.

Usage:
  python manage.py sync_store_offers
  python manage.py sync_store_offers --game ps-ac-shadows --store halagame
  python manage.py sync_store_offers --dry-run
  python manage.py sync_store_offers --queue --workers 2
  python manage.py sync_store_offers --discover-only
"""
from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from apps.marketplace.services_sync import (
    run_discovery_only,
    run_queued_store_sync,
    run_sync_store_offers,
)


class Command(BaseCommand):
    help = 'Crawl active stores and upsert in-stock game/capacity prices'

    def add_arguments(self, parser):
        parser.add_argument('--game', type=str, help='Only sync one game id')
        parser.add_argument('--store', type=str, help='Only sync one store id')
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Scrape and report without writing to the database',
        )
        parser.add_argument(
            '--discover',
            action='store_true',
            help='Also run discovery before price sync (off by default)',
        )
        parser.add_argument(
            '--discover-only',
            action='store_true',
            help='Only discover new games; do not sync prices',
        )
        parser.add_argument(
            '--queue',
            action='store_true',
            help='Sync all stores as a lightweight queue (recommended for full run)',
        )
        parser.add_argument(
            '--workers',
            type=int,
            default=2,
            help='Parallel store workers when using --queue (1-3)',
        )
        parser.add_argument(
            '--skip-fresh-hours',
            type=float,
            default=0,
            help='Skip game×store pairs synced within N hours (0 = always refresh)',
        )
        parser.add_argument(
            '--missing-only',
            action='store_true',
            help='Only sync games that currently have no in-stock offers',
        )

    def handle(self, *args, **options):
        try:
            if options.get('discover_only'):
                summary = run_discovery_only(
                    store_id=options.get('store'),
                    log=self.stdout.write,
                )
            elif options.get('queue') and not options.get('game') and not options.get(
                'store'
            ):
                summary = run_queued_store_sync(
                    missing_only=options.get('missing_only'),
                    discover=options.get('discover'),
                    skip_fresh_hours=options.get('skip_fresh_hours') or 0,
                    max_workers=options.get('workers') or 2,
                    log=self.stdout.write,
                )
            else:
                summary = run_sync_store_offers(
                    game_id=options.get('game'),
                    store_id=options.get('store'),
                    dry_run=options.get('dry_run'),
                    discover=options.get('discover'),
                    missing_only=options.get('missing_only'),
                    skip_fresh_hours=options.get('skip_fresh_hours') or 0,
                    log=self.stdout.write,
                )
        except ValueError as e:
            raise CommandError(str(e)) from e

        if summary.get('dry_run'):
            self.stdout.write(
                self.style.WARNING(
                    f"Dry-run: would upsert {summary.get('offer_count', 0)} offers "
                    '(no DB writes)'
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Done. upserted={summary.get('upserted', 0)} "
                    f"deleted={summary.get('deleted', 0)} "
                    f"in_stock_total={summary.get('offer_count', 0)} "
                    f"skipped_cap={summary.get('skipped_capacity', 0)} "
                    f"discovered={summary.get('discovered', 0)}"
                )
            )
