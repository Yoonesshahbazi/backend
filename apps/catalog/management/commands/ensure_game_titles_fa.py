from django.core.management.base import BaseCommand

from apps.catalog.services_titles import backfill_missing_title_fa


class Command(BaseCommand):
    help = (
        'Wipe / rebuild Game.title_fa with Iranian gaming word dictionary '
        '(no Google, no letter phonetics). Reports uncertain titles.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0)
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-resolve even when title_fa already has Persian letters',
        )
        parser.add_argument(
            '--wipe',
            action='store_true',
            help='Clear all title_fa before rebuilding from dictionary',
        )
        parser.add_argument(
            '--no-translate',
            action='store_true',
            help='Deprecated no-op (Google translate is always off)',
        )

    def handle(self, *args, **options):
        stats = backfill_missing_title_fa(
            limit=options['limit'],
            force=options['force'] or options['wipe'],
            wipe=options['wipe'],
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"scanned={stats['scanned']} updated={stats['updated']} "
                f"cleared={stats['cleared']} filled={stats['filled']} "
                f"uncertain={stats['uncertain_count']}"
            )
        )
        for row in stats.get('uncertain') or []:
            unk = ','.join(row.get('unknown') or []) or '-'
            self.stdout.write(f"UNCERTAIN\t{row['id']}\t{row['title']}\t{unk}")
