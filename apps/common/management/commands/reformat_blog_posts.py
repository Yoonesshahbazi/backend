from django.core.management.base import BaseCommand

from apps.common.services_blog import reformat_existing_posts


class Command(BaseCommand):
    help = (
        'Reformat blog posts: Gen Z UX voice + clean source from titles + ZoomG body HTML'
    )

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=200)
        parser.add_argument(
            '--retranslate',
            action='store_true',
            help='Re-run translator on original English body (slower)',
        )
        parser.add_argument(
            '--no-persist-covers',
            action='store_true',
            help='Skip downloading remote covers into /media/blog/',
        )

    def handle(self, *args, **options):
        summary = reformat_existing_posts(
            limit=max(1, int(options['limit'] or 200)),
            retranslate=bool(options['retranslate']),
            persist_covers=not bool(options['no_persist_covers']),
            log=lambda m: self.stdout.write(str(m)),
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
