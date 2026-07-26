"""
Crawl public Telegram shop channels into physical-store inventory.

Usage:
  python manage.py crawl_telegram_channels
  python manage.py crawl_telegram_channels --username gameparadise_official
  python manage.py crawl_telegram_channels --max-pages 5 --all
  python manage.py crawl_telegram_channels --seed-only
"""
from __future__ import annotations

from django.core.management.base import BaseCommand, CommandError

from apps.marketplace.models import TelegramCrawlChannel
from apps.marketplace.telegram_crawl.sync import (
    crawl_all_channels,
    crawl_channel,
    ensure_default_telegram_channels,
    normalize_username,
)


class Command(BaseCommand):
    help = 'Crawl Telegram shop channels → physical Store/Game/Offer rows'

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='Only crawl one channel username (with or without @)',
        )
        parser.add_argument(
            '--max-pages',
            type=int,
            default=3,
            help='t.me/s preview pages to fetch (default 3)',
        )
        parser.add_argument(
            '--all',
            action='store_true',
            help='Include disabled channels',
        )
        parser.add_argument(
            '--seed-only',
            action='store_true',
            help='Only ensure default channels/stores, do not crawl',
        )

    def handle(self, *args, **options):
        created = ensure_default_telegram_channels()
        if created:
            self.stdout.write(self.style.SUCCESS(f'Seeded {created} channel(s)'))
        if options['seed_only']:
            return

        max_pages = max(1, min(int(options['max_pages'] or 3), 20))
        username = (options.get('username') or '').strip()
        if username:
            user = normalize_username(username)
            channel = TelegramCrawlChannel.objects.filter(username__iexact=user).first()
            if not channel:
                raise CommandError(f'Channel @{user} not found. Add it in admin first.')
            result = crawl_channel(channel, max_pages=max_pages)
            self.stdout.write(str(result))
            if not result.get('ok'):
                raise CommandError(result.get('error') or 'crawl failed')
            return

        summary = crawl_all_channels(
            max_pages=max_pages,
            only_enabled=not options['all'],
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"channels={summary['channels']} games={summary['games']}"
            )
        )
        for row in summary.get('results') or []:
            self.stdout.write(
                f"  @{row.get('username')}: games={row.get('games')} "
                f"posts={row.get('posts')} status={row.get('status') or row.get('error')}"
            )
