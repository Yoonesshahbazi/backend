from django.core.management.base import BaseCommand

from apps.catalog.services_titles import backfill_missing_title_fa


class Command(BaseCommand):
    help = 'Fill missing / Latin-only Game.title_fa with Persian titles'

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=0,
            help='Max games to process (0 = all)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-resolve even when title_fa already has Persian letters',
        )
        parser.add_argument(
            '--no-translate',
            action='store_true',
            help='Skip Google translate; use known map + phonetic fallback only',
        )

    def handle(self, *args, **options):
        stats = backfill_missing_title_fa(
            limit=options['limit'],
            force=options['force'],
            translate=not options['no_translate'],
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"scanned={stats['scanned']} updated={stats['updated']} "
                f"still_latin={stats['still_latin']}"
            )
        )
