"""Unpublish off-topic / error crawled posts and prune the public news list."""
from django.core.management.base import BaseCommand

from apps.common.services_blog import (
    prune_crawled_blog_posts,
    unpublish_junk_crawled_posts,
    unpublish_near_duplicate_crawled_posts,
)


class Command(BaseCommand):
    help = 'Hide junk crawled blog posts and keep a short fresh news list.'

    def add_arguments(self, parser):
        parser.add_argument('--keep', type=int, default=28)

    def handle(self, *args, **opts):
        junk = unpublish_junk_crawled_posts(log=self.stdout.write)
        dupes = unpublish_near_duplicate_crawled_posts(log=self.stdout.write)
        pruned = prune_crawled_blog_posts(keep=opts['keep'], log=self.stdout.write)
        self.stdout.write(self.style.SUCCESS(f'junk={junk} dupes={dupes} pruned={pruned}'))
