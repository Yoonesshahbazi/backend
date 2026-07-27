from django.core.management.base import BaseCommand

from apps.catalog.services_covers import repair_game_covers


class Command(BaseCommand):
    help = (
        'Repair game covers: map dead /media URLs to /covers/{id}.* or Steam CDN. '
        'Use after Railway redeploys when local media is gone.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=500)
        parser.add_argument('--force', action='store_true')
        parser.add_argument(
            '--no-remote',
            action='store_true',
            help='Only remap to local /covers or inherit siblings; no Steam/Wikipedia',
        )
        parser.add_argument(
            '--remote-limit',
            type=int,
            default=25,
            help='Max Steam/Wikipedia lookups per run (default 25)',
        )

    def handle(self, *args, **options):
        summary = repair_game_covers(
            limit=max(1, int(options['limit'] or 500)),
            force=bool(options['force']),
            remote=not bool(options['no_remote']),
            remote_limit=max(0, int(options['remote_limit'] or 0)),
            log=lambda m: self.stdout.write(str(m)),
        )
        self.stdout.write(self.style.SUCCESS(str(summary)))
