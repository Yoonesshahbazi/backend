"""
Fetch one-paragraph Persian stories from Steam / PlayStation Store / Wikipedia.

Usage:
  python manage.py fetch_game_descriptions
  python manage.py fetch_game_descriptions --force
  python manage.py fetch_game_descriptions --game ps-alan-wake-2
  python manage.py fetch_game_descriptions --limit 20
"""
from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.catalog.services_descriptions import backfill_game_descriptions


class Command(BaseCommand):
    help = 'Fill Game.description from Steam / PlayStation Store / Wikipedia'

    def add_arguments(self, parser):
        parser.add_argument('--game', type=str, default='', help='Only one game id')
        parser.add_argument(
            '--force',
            action='store_true',
            help='Overwrite existing non-placeholder descriptions too',
        )
        parser.add_argument(
            '--include-curated',
            action='store_true',
            help='Also overwrite Wave-1 curated game stories (default: skip)',
        )
        parser.add_argument('--limit', type=int, default=0, help='Max updates')
        parser.add_argument(
            '--sleep',
            type=float,
            default=0.35,
            help='Delay between games (seconds)',
        )

    def handle(self, *args, **options):
        summary = backfill_game_descriptions(
            game_id=(options.get('game') or '').strip(),
            force=bool(options.get('force')),
            limit=int(options.get('limit') or 0),
            sleep_s=float(options.get('sleep') or 0.35),
            include_curated=bool(options.get('include_curated')),
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
