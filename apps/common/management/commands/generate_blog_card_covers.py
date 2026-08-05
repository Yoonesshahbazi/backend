"""Generate *-800.webp siblings for existing /media/blog/ covers (list tiles)."""

from django.core.management.base import BaseCommand

from apps.common.media_service import write_blog_card_variant
from apps.common.models import BlogPost


def _media_blog_relative(url: str) -> str:
    u = (url or '').strip()
    if not u:
        return ''
    marker = '/media/blog/'
    idx = u.find(marker)
    if idx < 0:
        if u.startswith('blog/'):
            return u
        return ''
    return u[idx + len('/media/') :]


class Command(BaseCommand):
    help = 'Write 800w WebP card variants next to durable blog cover files'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=0, help='Max posts (0 = all)')

    def handle(self, *args, **options):
        limit = int(options.get('limit') or 0)
        qs = (
            BlogPost.objects.exclude(cover_image='')
            .order_by('-id')
            .values_list('cover_image', flat=True)
        )
        if limit > 0:
            qs = qs[:limit]

        created = 0
        skipped = 0
        failed = 0
        seen = set()
        for cover in qs:
            rel = _media_blog_relative(cover)
            if not rel or rel in seen:
                skipped += 1
                continue
            seen.add(rel)
            out = write_blog_card_variant(rel)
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
