from django.core.management.base import BaseCommand

from apps.catalog.game_stories import ensure_game_stories


class Command(BaseCommand):
    help = 'Upsert curated Persian plot summaries into Game.description (Wave 1 hot games)'

    def add_arguments(self, parser):
        parser.add_argument('--game', type=str, default='', help='Only one game id')
        parser.add_argument(
            '--force',
            action='store_true',
            help='Overwrite existing descriptions (including store blurbs)',
        )

    def handle(self, *args, **options):
        summary = ensure_game_stories(
            game_id=(options.get('game') or '').strip(),
            force=bool(options.get('force')),
            log=self.stdout.write,
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
