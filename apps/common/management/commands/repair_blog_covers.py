from django.core.management.base import BaseCommand

from apps.common.services_blog import repair_blog_covers


class Command(BaseCommand):
    help = 'Re-fetch blog cover images from source pages (fix dead /media URLs)'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=200)

    def handle(self, *args, **options):
        summary = repair_blog_covers(
            limit=max(1, int(options['limit'] or 200)),
            log=lambda m: self.stdout.write(str(m)),
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
