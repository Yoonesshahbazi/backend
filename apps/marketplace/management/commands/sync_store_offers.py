"""
Sync live store offers into the database.

Usage:
  python manage.py sync_store_offers
  python manage.py sync_store_offers --game ps-ac-shadows --store halagame
  python manage.py sync_store_offers --dry-run
"""
from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from apps.marketplace.services_sync import run_sync_store_offers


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
            '--no-discover',
            action='store_true',
            help='Do not auto-create newly found legal-account games',
        )
        parser.add_argument(
            '--missing-only',
            action='store_true',
            help='Only sync games that currently have no in-stock offers',
        )

    def handle(self, *args, **options):
        try:
            summary = run_sync_store_offers(
                game_id=options.get('game'),
                store_id=options.get('store'),
                dry_run=options.get('dry_run'),
                discover=not options.get('no_discover') and not options.get('missing_only'),
                missing_only=options.get('missing_only'),
                log=self.stdout.write,
            )
        except ValueError as e:
            raise CommandError(str(e)) from e

        if summary.get('dry_run'):
            self.stdout.write(
                self.style.WARNING(
                    f"Dry-run: would upsert {summary['offer_count']} offers (no DB writes)"
                )
            )
        else:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Done. upserted={summary['upserted']} deleted={summary['deleted']} "
                    f"in_stock_total={summary['offer_count']} "
                    f"skipped_cap={summary['skipped_capacity']} "
                    f"discovered={summary.get('discovered', 0)}"
                )
            )
