from django.core.management.base import BaseCommand

from apps.common.services_blog import reformat_existing_posts


class Command(BaseCommand):
    help = (
        'Reformat crawled blog posts: Gen Z gaming voice + clean titles + ZoomG HTML. '
        'Skips original Coremega SEO pillar/campaign posts.'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--limit',
            type=int,
            default=200,
            help='Max crawled posts to rewrite (SEO originals always skipped)',
        )
        parser.add_argument(
            '--retranslate',
            action='store_true',
            help=(
                'Force Google translate from original English body even when short; '
                'English body is already preferred when length >= 60 chars'
            ),
        )
        parser.add_argument(
            '--no-persist-covers',
            action='store_true',
            help='Skip downloading remote covers into /media/blog/',
        )

        parser.add_argument(
            '--published',
            action='store_true',
            help='Only rewrite currently published crawled posts',
        )

    def handle(self, *args, **options):
        summary = reformat_existing_posts(
            limit=max(1, int(options['limit'] or 200)),
            retranslate=bool(options['retranslate']),
            persist_covers=not bool(options['no_persist_covers']),
            published_only=bool(options['published']),
            log=lambda m: self.stdout.write(str(m)),
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
