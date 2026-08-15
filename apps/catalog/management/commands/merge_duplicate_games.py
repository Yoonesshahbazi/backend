"""Merge catalog games that fold to the same title (Yōtei vs Yotei)."""
from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.catalog.services_dedupe import merge_duplicate_catalog_games


class Command(BaseCommand):
    help = (
        'Merge Game rows whose titles match after diacritic folding '
        '(e.g. Ghost of Yōtei and Ghost of Yotei).'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply',
            action='store_true',
            help='Perform the merge. Default is dry-run.',
        )

    def handle(self, *args, **options):
        apply = bool(options.get('apply'))
        rows = merge_duplicate_catalog_games(apply=apply)
        if not rows:
            self.stdout.write('No duplicate catalog games found.')
            return
        for row in rows:
            self.stdout.write(
                f'{row.get("removed")} ({row.get("removed_title")}) → '
                f'{row.get("keeper")} ({row.get("keeper_title")})'
            )
        self.stdout.write(f'\nTotal: {len(rows)}')
        if not apply:
            self.stdout.write('Dry-run only. Re-run with --apply to merge.')
            return
        self.stdout.write(self.style.SUCCESS(f'Merged {len(rows)} duplicate game(s).'))
