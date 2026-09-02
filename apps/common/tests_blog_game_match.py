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

    def test_numbered_game_requires_version_in_text(self):
        Game.objects.create(
            id='ps-spiderman2',
            title="Marvel's Spider-Man 2",
            title_fa='اسپایدرمن ۲',
            console='playstation',
            legal_account=True,
        )
        Game.objects.create(
            id='ps-marvels-spider-man-game-of-the-year-edition',
            title="Marvel's Spider-Man Game of the Year Edition",
            title_fa='اسپایدرمن GOTY',
            console='playstation',
            legal_account=True,
        )
        clear_catalog_match_cache()
        self.assertIsNone(
            match_catalog_game(
                "Tom Holland's wild Spider-Man workout went viral"
            )
        )
        self.assertIsNone(
            match_catalog_game(
                'New York citizen receives letters to Spider-Man'
            )
        )
        hit = match_catalog_game("Marvel's Spider-Man 2 New Game Plus tips")
        self.assertIsNotNone(hit)
        self.assertEqual(hit.game_id, 'ps-spiderman2')

    def test_off_topic_hardware_and_mcu(self):
        from apps.common.blog_game_match import is_off_topic_blog

        self.assertTrue(
            is_off_topic_blog(
                'CyberPowerPC RTX 5070 prebuilt drops to $1399',
                '',
            )
        )
        self.assertTrue(is_off_topic_blog('Doctor Doom MCU Comic-Con panel', ''))
        self.assertTrue(
            is_off_topic_blog(
                "Sony Announces Wolverine PS5 Console, But It Won't Play Discs",
                'بدون درایو',
            )
        )
        self.assertTrue(
            is_off_topic_blog(
                "Brand New Day is giving Marvel's Spider-Man 2 a box office boost",
                '',
            )
        )
        self.assertFalse(
            is_off_topic_blog('Beast of Reincarnation review', 'boss fights')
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
            side_effect=lambda text, kind='body', **kw: 'نقد بازی و ظرفیت اکانت را قبل خرید ببین. ' * 20,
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

    def test_prune_keeps_newest_crawled_only(self):
        from django.utils import timezone

        from apps.common.models import BlogPost
        from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX
        from apps.common.services_blog import prune_crawled_blog_posts

        now = timezone.now()
        BlogPost.objects.create(
            slug='keep-seo',
            source_url=f'{ORIGINAL_SOURCE_PREFIX}keep-seo',
            title='SEO',
            title_fa='راهنما',
            is_published=True,
            is_indexable=True,
            published_at=now,
        )
        for i in range(5):
            BlogPost.objects.create(
                slug=f'news-{i}-aaaaaa{i}',
                source_url=f'https://www.eurogamer.net/n-{i}',
                title=f'News {i}',
                title_fa=f'خبر {i}',
                related_game_id='ps-beast-of-reincarnation',
                is_published=True,
                published_at=now,
            )
        n = prune_crawled_blog_posts(keep=2)
        self.assertEqual(n, 3)
        self.assertTrue(BlogPost.objects.get(slug='keep-seo').is_published)
        self.assertEqual(
            BlogPost.objects.filter(
                is_published=True, source_url__startswith='https://www.eurogamer.net/'
            ).count(),
            2,
        )

    def test_unpublish_junk_hides_english_and_offtopic(self):
        from django.utils import timezone

        from apps.common.models import BlogPost
        from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX
        from apps.common.services_blog import unpublish_junk_crawled_posts

        now = timezone.now()
        BlogPost.objects.create(
            slug='keep-original',
            source_url=f'{ORIGINAL_SOURCE_PREFIX}keep-original',
            title='Guide',
            title_fa='راهنمای خرید اکانت قانونی',
            excerpt_fa='قبل خرید قیمت را مقایسه کن.',
            is_published=True,
            published_at=now,
        )
        BlogPost.objects.create(
            slug='keep-fa-news',
            source_url='https://www.eurogamer.net/beast-ok',
            title='Beast of Reincarnation review',
            title_fa='نقد بازی و قیمت اکانت قانونی قبل خرید',
            excerpt_fa='قبل خرید ظرفیت و قیمت را ببین.',
            body_fa=(
                '<p class="blog-lead">نقد Beast of Reincarnation را کامل خواندیم و '
                'ظرفیت اکانت را جدا کردیم. ' + ('گیم‌پلی باس‌فایت و قیمت قانونی را مقایسه کن. ' * 18)
                + '</p>'
            ),
            related_game_id='ps-beast-of-reincarnation',
            is_published=True,
            published_at=now,
        )
        BlogPost.objects.create(
            slug='junk-english',
            source_url='https://www.eurogamer.net/english-leftover',
            title='Alan Wake 2 sales numbers',
            title_fa="After a slow start, Alan Wake 2 is finally doing the numbers",
            excerpt_fa='Remedy hit another milestone this week.',
            related_game_id='ps-alan-wake-2',
            is_published=True,
            published_at=now,
        )
        BlogPost.objects.create(
            slug='junk-pc',
            source_url='https://www.ign.com/cyberpower',
            title='CyberPowerPC RTX 5070 prebuilt',
            title_fa='کیس گیمینگ با RTX',
            excerpt_fa='لپ‌تاپ و کارت گرافیک.',
            related_game_id='ps-alan-wake-2',
            is_published=True,
            published_at=now,
        )
        n = unpublish_junk_crawled_posts()
        self.assertGreaterEqual(n, 2)
        self.assertTrue(BlogPost.objects.get(slug='keep-original').is_published)
        self.assertTrue(BlogPost.objects.get(slug='keep-fa-news').is_published)
        self.assertFalse(BlogPost.objects.get(slug='junk-english').is_published)
        self.assertFalse(BlogPost.objects.get(slug='junk-pc').is_published)

    def test_unpublish_junk_hides_google_news_title_stub(self):
        from django.utils import timezone

        from apps.common.models import BlogPost
        from apps.common.services_blog import unpublish_junk_crawled_posts

        now = timezone.now()
        BlogPost.objects.create(
            slug='gta-6-8909eb21',
            source_url='https://news.google.com/rss/articles/CBMi-kotaku-gta6',
            title='Beast of Reincarnation GTA 6 leak recap',
            title_fa='درست حدس زدید، لو رفتن دیگری از GTA 6 در تایم لاین منتشر',
            excerpt_fa='درست حدس زدید، لو رفتن دیگری از GTA 6 در تایم لاین منتشر شد Kotaku',
            body_fa=(
                '<p class="blog-lead">درست حدس زدید، لو رفتن دیگری از GTA 6 در تایم لاین '
                'منتشر شد، و این یکی دارای NPC است که یک شوخی ویروسی 2021 را بازسازی می کند Kotaku</p>\n'
                '<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-gta6">'
                'مقایسه قیمت اکانت GTA 6</a></p>'
            ),
            related_game_id='ps-beast-of-reincarnation',
            is_published=True,
            published_at=now,
        )
        n = unpublish_junk_crawled_posts()
        self.assertGreaterEqual(n, 1)
        self.assertFalse(BlogPost.objects.get(slug='gta-6-8909eb21').is_published)

    def test_ingest_skips_google_news_wrapper(self):
        from unittest.mock import patch

        site = TrustedSite.objects.create(
            id='kotaku-gn',
            name='Kotaku',
            url='https://kotaku.com/',
            feed_url='https://kotaku.com/rss',
            is_active=True,
        )
        with patch('apps.common.services_blog.localize_blog_fa', side_effect=AssertionError('no translate')):
            post = ingest_item(
                site,
                {
                    'title': 'Another GTA 6 Leak Has Hit The Timeline',
                    'link': 'https://news.google.com/rss/articles/CBMi-stub',
                    'summary': 'Another GTA 6 Leak Has Hit The Timeline Kotaku',
                    'body_html': '<p>Another GTA 6 Leak Has Hit The Timeline Kotaku</p>',
                },
                require_catalog_match=True,
            )
        self.assertIsNone(post)

    def test_ingest_skips_title_only_rss_stub(self):
        from unittest.mock import patch

        site = TrustedSite.objects.create(
            id='kotaku-thin',
            name='Kotaku',
            url='https://kotaku.com/',
            feed_url='https://kotaku.com/rss',
            is_active=True,
        )
        with patch('apps.common.services_blog.localize_blog_fa', side_effect=AssertionError('no translate')):
            post = ingest_item(
                site,
                {
                    'title': 'Beast of Reincarnation review leak',
                    'link': 'https://kotaku.com/beast-reincarnation-thin-stub',
                    'summary': 'Beast of Reincarnation review leak Kotaku',
                    'body_html': '<p>Beast of Reincarnation review leak Kotaku</p>',
                },
                require_catalog_match=True,
            )
        self.assertIsNone(post)

    def test_ingest_ignores_summary_only_catalog_mention(self):
        Game.objects.create(
            id='ps-crimson-desert',
            title='Crimson Desert',
            title_fa='کریمسون دزرت',
            console='playstation',
            legal_account=True,
        )
        clear_catalog_match_cache()
        site = TrustedSite.objects.create(
            id='eurogamer-summary',
            name='Eurogamer',
            url='https://www.eurogamer.net/',
            feed_url='https://www.eurogamer.net/feed',
            is_active=True,
        )
        post = ingest_item(
            site,
            {
                'title': 'Pokemon-like DokeV is targeting a 2028 launch',
                'link': 'https://www.eurogamer.net/articles/dokev-summary-only',
                'summary': 'Pearl Abyss, maker of Crimson Desert, is still working on it.',
                'body_html': '<p>Studio news only.</p>',
            },
            require_catalog_match=True,
        )
        self.assertIsNone(post)

    def test_match_ignores_trailing_studio_name_drop(self):
        Game.objects.create(
            id='ps-crimson-desert',
            title='Crimson Desert',
            title_fa='کریمسون دزرت',
            console='playstation',
            legal_account=True,
        )
        Game.objects.create(
            id='ps-borderlands4',
            title='Borderlands 4',
            title_fa='بوردرلندز ۴',
            console='playstation',
            legal_account=True,
        )
        Game.objects.create(
            id='ps-baldurs-gate-3',
            title="Baldur's Gate 3",
            title_fa='بالدورز گیت ۳',
            console='playstation',
            legal_account=True,
        )
        clear_catalog_match_cache()
        self.assertIsNone(
            match_catalog_game(
                'Pokemon-like DokeV is "targeting a launch in the second half of 2028," '
                'nearly 10 years after it was revealed by Crimson Desert studio Pearl Abyss'
            )
        )
        self.assertIsNone(
            match_catalog_game(
                "Saber CEO Confirms New Game Trailer Contains A Shot At Gearbox's "
                'Randy Pitchford As Payback Over A Borderlands 4 Joke'
            )
        )
        hit = match_catalog_game(
            "I've played Larian's RPG for over 1000 hours, "
            "and these are the 5 best ways to replay Baldur's Gate 3"
        )
        self.assertIsNotNone(hit)
        self.assertEqual(hit.game_id, 'ps-baldurs-gate-3')

    def test_unpublish_near_duplicates_same_game(self):
        from django.utils import timezone

        from apps.common.models import BlogPost
        from apps.common.services_blog import unpublish_near_duplicate_crawled_posts

        now = timezone.now()
        for i, title in enumerate(
            (
                "Newly discovered Demon's Souls prototype footage reveals a scrapped first-person mode",
                "Newly Discovered Demon's Souls Prototype Footage Shows Scrapped First-Person Option",
                "Demon's Souls Prototype Video Reveals Game's Original First-Person Perspective",
            )
        ):
            BlogPost.objects.create(
                slug=f'demon-dupe-{i}-aaaaaa{i}',
                source_url=f'https://www.ign.com/demon-{i}',
                title=title,
                title_fa='نمونه اولیه',
                related_game_id='ps-demon',
                is_published=True,
                published_at=now,
            )
        BlogPost.objects.create(
            slug='bf6-mode-aaaaaa9',
            source_url='https://www.ign.com/bf6-mode',
            title='Battlefield 6 Removed A Fan-Favorite Mode',
            title_fa='حالت محبوب حذف شد',
            related_game_id='ps-battlefield-6',
            is_published=True,
            published_at=now,
        )
        n = unpublish_near_duplicate_crawled_posts()
        self.assertEqual(n, 2)
        self.assertEqual(
            BlogPost.objects.filter(
                is_published=True, related_game_id='ps-demon'
            ).count(),
            1,
        )
        self.assertTrue(BlogPost.objects.get(slug='bf6-mode-aaaaaa9').is_published)

    def test_ensure_default_trusted_sites_includes_eurogamer(self):
        n = ensure_default_trusted_sites()
        self.assertGreaterEqual(n, 1)
        site = TrustedSite.objects.get(id='eurogamer')
        self.assertEqual(site.feed_url, 'https://www.eurogamer.net/feed')
        self.assertTrue(site.is_active)
