from django.test import SimpleTestCase, TestCase

from apps.catalog.models import Game
from apps.common.blog_game_match import (
    clear_catalog_match_cache,
    game_price_cta_html,
    match_catalog_game,
    should_index_matched_post,
)
from apps.common.models import TrustedSite
from apps.common.services_blog import ensure_default_trusted_sites, ingest_item


class BlogGameMatchUnitTests(SimpleTestCase):
    def test_cta_html_points_at_game_path(self):
        from apps.common.blog_game_match import CatalogHit

        hit = CatalogHit(game_id='ps-astro', title='Astro Bot', needle='astro bot')
        html = game_price_cta_html(hit)
        self.assertIn('/game/ps-astro', html)
        self.assertIn('blog-cta-link', html)


class BlogGameMatchDbTests(TestCase):
    def setUp(self):
        clear_catalog_match_cache()
        Game.objects.create(
            id='ps-beast-of-reincarnation',
            title='Beast of Reincarnation',
            title_fa='Beast of Reincarnation',
            console='playstation',
            legal_account=True,
        )
        Game.objects.create(
            id='ps-call-of-duty-black-ops-7',
            title='Call of Duty: Black Ops 7',
            title_fa='بلک اپس ۷',
            console='playstation',
            legal_account=True,
        )
        clear_catalog_match_cache()

    def test_matches_catalog_title_and_version(self):
        hit = match_catalog_game(
            'Beast of Reincarnation review — In the shadow of the colossus'
        )
        self.assertIsNotNone(hit)
        self.assertEqual(hit.game_id, 'ps-beast-of-reincarnation')

        hit2 = match_catalog_game('Black Ops 7 season notes for multiplayer')
        self.assertIsNotNone(hit2)
        self.assertEqual(hit2.game_id, 'ps-call-of-duty-black-ops-7')

    def test_rejects_unrelated_hardware_news(self):
        self.assertIsNone(
            match_catalog_game(
                'I built an entire PC out of the best Prime Day component deals'
            )
        )

    def test_rejects_weak_of_war_collision(self):
        Game.objects.create(
            id='ps-middle-earth-shadow-of-war',
            title='Middle-earth: Shadow of War',
            title_fa='Middle-earth Shadow of War',
            console='playstation',
            legal_account=True,
        )
        clear_catalog_match_cache()
        # Must not bind God of War news to Shadow of War via "of war"
        self.assertIsNone(match_catalog_game('God of War Laufey release date announced'))

    def test_ingest_skips_without_catalog_match(self):
        site = TrustedSite.objects.create(
            id='eurogamer',
            name='Eurogamer',
            url='https://www.eurogamer.net/',
            feed_url='https://www.eurogamer.net/feed',
            is_active=True,
        )
        post = ingest_item(
            site,
            {
                'title': 'Random GPU launch unrelated to our catalog',
                'link': 'https://www.eurogamer.net/articles/gpu-test-1',
                'summary': 'Hardware only',
                'body_html': '<p>No game here</p>',
            },
            require_catalog_match=True,
        )
        self.assertIsNone(post)

    def test_ingest_enriches_matched_post(self):
        site = TrustedSite.objects.create(
            id='eurogamer2',
            name='Eurogamer',
            url='https://www.eurogamer.net/',
            feed_url='https://www.eurogamer.net/feed',
            is_active=True,
        )
        # Avoid LLM/translate network: pass already-localized-looking body via monkeypatch
        from unittest.mock import patch

        with patch(
            'apps.common.services_blog.localize_blog_fa',
            side_effect=lambda text, kind='body', **kw: text,
        ):
            post = ingest_item(
                site,
                {
                    'title': 'Beast of Reincarnation review',
                    'link': 'https://www.eurogamer.net/articles/beast-review-1',
                    'summary': 'In the shadow of the colossus.',
                    'body_html': '<p>' + ('Great boss fights. ' * 40) + '</p>',
                },
                require_catalog_match=True,
            )
        self.assertIsNotNone(post)
        self.assertEqual(post.related_game_id, 'ps-beast-of-reincarnation')
        self.assertIn('/game/ps-beast-of-reincarnation', post.body_fa)
        self.assertTrue(
            should_index_matched_post(
                body_html=post.body_fa,
                cover_image=post.cover_image,
                hit=match_catalog_game(post.title),
            )
        )

    def test_ensure_default_trusted_sites_includes_eurogamer(self):
        n = ensure_default_trusted_sites()
        self.assertGreaterEqual(n, 1)
        site = TrustedSite.objects.get(id='eurogamer')
        self.assertEqual(site.feed_url, 'https://www.eurogamer.net/feed')
        self.assertTrue(site.is_active)
