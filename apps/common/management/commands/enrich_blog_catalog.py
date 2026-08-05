"""Attach /game/ CTAs + is_indexable to existing crawled posts that match catalog."""

from django.core.management.base import BaseCommand

from apps.common.blog_game_match import (
    body_has_game_cta,
    clear_catalog_match_cache,
    game_price_cta_html,
    iter_enrichable_posts,
    match_catalog_game_from_parts,
    should_index_matched_post,
)
from apps.common.models import BlogPost
from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX


class Command(BaseCommand):
    help = 'Enrich crawled blog posts with catalog game CTAs and indexability flags'

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=300)
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Report matches without writing',
        )

    def handle(self, *args, **options):
        limit = int(options['limit'] or 300)
        dry = bool(options['dry_run'])
        clear_catalog_match_cache()

        # Original SEO pillars always indexable
        seo_n = BlogPost.objects.filter(
            source_url__startswith=ORIGINAL_SOURCE_PREFIX
        ).update(is_indexable=True)

        qs = (
            BlogPost.objects.exclude(source_url__startswith=ORIGINAL_SOURCE_PREFIX)
            .order_by('-published_at')[:limit]
        )
        matched = 0
        indexed = 0
        updated = 0
        for post in iter_enrichable_posts(qs):
            hit = match_catalog_game_from_parts(
                post.title or '',
                post.title_fa or '',
                post.excerpt or '',
                post.excerpt_fa or '',
            )
            if not hit:
                if post.is_indexable or post.related_game_id or 'blog-cta' in (
                    post.body_fa or ''
                ):
                    if not dry:
                        import re

                        body = re.sub(
                            r'<p class="blog-cta">[\s\S]*?</p>\s*',
                            '',
                            post.body_fa or '',
                        )
                        post.body_fa = body
                        post.is_indexable = False
                        post.related_game_id = ''
                        post.save(
                            update_fields=[
                                'body_fa',
                                'is_indexable',
                                'related_game_id',
                                'updated_at',
                            ]
                        )
                        updated += 1
                continue

            matched += 1
            body = post.body_fa or ''
            if not body_has_game_cta(body, hit.game_id):
                body = f'{body.rstrip()}\n{game_price_cta_html(hit)}\n'
            indexable = should_index_matched_post(
                body_html=body,
                cover_image=post.cover_image or '',
                hit=hit,
            )
            if indexable:
                indexed += 1
            self.stdout.write(
                f'{"DRY " if dry else ""}{post.slug} → {hit.game_id} '
                f'indexable={indexable}'
            )
            if dry:
                continue
            post.body_fa = body
            post.related_game_id = hit.game_id
            post.is_indexable = indexable
            post.save(
                update_fields=[
                    'body_fa',
                    'related_game_id',
                    'is_indexable',
                    'updated_at',
                ]
            )
            updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'Done: seo_flagged={seo_n} matched={matched} '
                f'indexable={indexed} updated={updated} dry={dry}'
            )
        )
