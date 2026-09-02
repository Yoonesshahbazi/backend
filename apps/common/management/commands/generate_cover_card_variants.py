"""Generate *-400.webp siblings for existing /media/covers/ (homepage cards)."""

from django.core.management.base import BaseCommand

from apps.catalog.models import Game
from apps.common.media_service import write_cover_card_variant


def _media_cover_relative(url: str) -> str:
    u = (url or '').strip()
    if not u:
        return ''
    marker = '/media/covers/'
    idx = u.find(marker)
    if idx < 0:
        if u.startswith('covers/'):
            return u
        return ''
    return u[idx + len('/media/') :]


class Command(BaseCommand):
    help = 'Write 400w WebP card variants next to durable game cover files'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0, help='Max games (0 = all)')
        parser.add_argument(
            '--force',
            action='store_true',
            help='Overwrite existing -400.webp siblings',
        )

    def handle(self, *args, **options):
        limit = int(options.get('limit') or 0)
        overwrite = bool(options.get('force'))
        qs = (
            Game.objects.exclude(cover='')
            .order_by('-id')
            .values_list('cover', flat=True)
        )
        if limit > 0:
            qs = qs[:limit]

        created = 0
        skipped = 0
        failed = 0
        seen = set()
        for cover in qs:
            rel = _media_cover_relative(cover)
            if not rel or rel in seen:
                skipped += 1
                continue
            seen.add(rel)
            out = write_cover_card_variant(rel, overwrite=overwrite)
            if out:
                created += 1
                self.stdout.write(f'ok {out}')
            else:
                failed += 1
                self.stdout.write(self.style.WARNING(f'miss {rel}'))

        self.stdout.write(
            self.style.SUCCESS(
                f'Done: created_or_exists={created} skipped={skipped} failed={failed}'
            )
        )
