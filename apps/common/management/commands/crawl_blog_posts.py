from pathlib import Path

from django.core.management.base import BaseCommand

from apps.common.services_blog import crawl_trusted_sites, ensure_default_trusted_sites


class Command(BaseCommand):
    help = (
        'Crawl trusted gaming news sites, translate to Persian, publish BlogPost rows. '
        'Schedule every 5 hours (Railway cron / external scheduler).'
    )

    def add_arguments(self, parser):
        parser.add_argument('--site', type=str, help='Only crawl one trusted site id')
        parser.add_argument(
            '--per-site',
            type=int,
            default=1,
            help='Max new posts per site (default 1)',
        )
        parser.add_argument(
            '--seed',
            action='store_true',
            help='Ensure default Kotaku/IGN/GameSpot/GamesRadar rows exist',
        )

    def handle(self, *args, **options):
        if options['seed']:
            n = ensure_default_trusted_sites()
            self.stdout.write(self.style.SUCCESS(f'Seeded/ensured trusted sites (+{n} new)'))

        def log(msg: str):
            self.stdout.write(str(msg))

        summary = crawl_trusted_sites(
            site_id=options.get('site') or None,
            per_site=max(1, int(options['per_site'] or 1)),
            log=log,
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
        # touch marker for ops
        Path('/tmp').mkdir(exist_ok=True)
