"""Sync offers for the month-1 launch game set only."""
from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.catalog.launch_games import LAUNCH_GAME_IDS
from apps.catalog.models import Game
from apps.marketplace.services_sync import run_sync_store_offers


class Command(BaseCommand):
    help = 'Crawl stores for the 20 launch games and upsert in-stock offers'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Scrape without writing to the database',
        )
        parser.add_argument(
            '--mark-featured',
            action='store_true',
            help='Set featured=True on launch games (and False on others)',
        )

    def handle(self, *args, **options):
        if options.get('mark_featured'):
            Game.objects.exclude(id__in=LAUNCH_GAME_IDS).update(featured=False)
            updated = Game.objects.filter(id__in=LAUNCH_GAME_IDS).update(featured=True)
            self.stdout.write(self.style.SUCCESS(f'Marked featured={updated} launch games'))

        existing = list(
            Game.objects.filter(id__in=LAUNCH_GAME_IDS).values_list('id', flat=True)
        )
        missing = [gid for gid in LAUNCH_GAME_IDS if gid not in existing]
        if missing:
            self.stdout.write(self.style.WARNING(f'Missing launch games in DB: {missing}'))

        total_upserted = 0
        for gid in existing:
            self.stdout.write(f'\n=== Launch sync: {gid}')
            summary = run_sync_store_offers(
                game_id=gid,
                dry_run=options.get('dry_run'),
                discover=False,
                log=self.stdout.write,
            )
            total_upserted += summary.get('upserted') or 0
            self.stdout.write(str(summary))

        self.stdout.write(
            self.style.SUCCESS(
                f'Done. games={len(existing)} upserted_total={total_upserted}'
            )
        )
