"""Blog / trusted-site crawler pure helpers (no network)."""
from __future__ import annotations

import re
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from apps.common.services_blog import (
    _escape_html,
    _first_image,
    _split_paragraphs,
    _strip_html,
    _crawl_slug_root,
    clean_title_of_source,
    looks_like_fetch_error,
    parse_feed,
)


RSS_SAMPLE = b"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Sample</title>
    <item>
      <title>Game News Title</title>
      <link>https://example.com/news/1</link>
      <description><![CDATA[<p>Hello <b>world</b></p><img src="https://cdn.example/a.jpg"/>]]></description>
      <pubDate>Mon, 01 Jan 2024 12:00:00 GMT</pubDate>
      <guid>https://example.com/news/1</guid>
    </item>
  </channel>
</rss>
"""


class BlogFeedParseTests(SimpleTestCase):
    def test_parse_rss_item_fields(self):
        items = parse_feed(RSS_SAMPLE)
        self.assertEqual(len(items), 1)
        item = items[0]
        self.assertEqual(item['title'], 'Game News Title')
        self.assertEqual(item['link'], 'https://example.com/news/1')
        self.assertIn('Hello', item['summary'])
        self.assertTrue(item['image'].endswith('a.jpg') or 'a.jpg' in item['image'])


class BlogTextHelperTests(SimpleTestCase):
    def test_strip_and_escape_html(self):
        self.assertEqual(_strip_html('<b>hi</b>'), 'hi')
        self.assertIn('&lt;', _escape_html('<script>'))

    def test_first_image(self):
        html = '<p>x</p><img src="/img/cover.png" />'
        self.assertTrue(_first_image(html, 'https://ex.com').endswith('/img/cover.png'))

    def test_split_paragraphs(self):
        a = 'A' * 160
        b = 'B' * 160
        parts = _split_paragraphs(f'{a}\n\n{b}')
        self.assertGreaterEqual(len(parts), 2)

    def test_clean_title_of_source(self):
        cleaned = clean_title_of_source('Title - Zoomg', None)
        self.assertTrue(cleaned)
        self.assertNotIn('<', cleaned)

    def test_looks_like_fetch_error_rejects_google_500_shell(self):
        junk = (
            'Error 500 (Server Error)!!1500.That’s an error.'
            'There was an error. Please try again later.That’s all we know.'
        )
        self.assertTrue(looks_like_fetch_error(junk))
        self.assertFalse(
            looks_like_fetch_error(
                "Baldur's Gate 3 mods can make it feel like the next Skyrim."
            )
        )

    def test_low_quality_fa_rejects_urdu_and_error(self):
        from apps.common.services_blog import is_low_quality_fa

        self.assertTrue(is_low_quality_fa('Error 500 (Server Error)!!1500'))
        self.assertTrue(is_low_quality_fa('سینڈی تام هالند تمرین کرد'))
        self.assertFalse(is_low_quality_fa('قیمت اکانت قانونی را قبل خرید مقایسه کن.'))

    def test_thin_crawled_body_is_headline_plus_cta(self):
        from apps.common.services_blog import (
            is_google_news_url,
            is_thin_crawled_body,
            is_thin_source_text,
        )

        stub = (
            '<p class="blog-lead">درست حدس زدید، لو رفتن دیگری از GTA 6 در تایم لاین '
            'منتشر شد Kotaku</p>\n'
            '<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-gta6">'
            'مقایسه قیمت اکانت GTA 6</a></p>'
        )
        self.assertTrue(
            is_thin_crawled_body(
                stub,
                title='درست حدس زدید، لو رفتن دیگری از GTA 6 در تایم لاین منتشر شد',
            )
        )
        self.assertTrue(is_thin_source_text('Another GTA 6 Leak Kotaku', title='Another GTA 6 Leak'))
        self.assertTrue(is_google_news_url('https://news.google.com/rss/articles/CBMi123'))
        real = '<p class="blog-lead">' + ('گیم‌پلی بیلد لیک را از نسخه نهایی جدا کن. ' * 20) + '</p>'
        self.assertFalse(is_thin_crawled_body(real, title='لیک GTA 6'))
        self.assertFalse(
            is_thin_source_text(
                ('Rockstar showed an NPC repeating a 2021 prank in a GTA 6 build. ' * 12),
                title='Another GTA 6 leak',
            )
        )

    def test_prefer_hires_cover_url_upgrades_gamespot_thumbs(self):
        from apps.common.services_blog import GTA6_LEAK_COVER, prefer_hires_cover_url

        tiny = 'https://www.gamespot.com/a/uploads/scale_tiny/1574/foo.jpg'
        self.assertEqual(
            prefer_hires_cover_url(tiny),
            'https://www.gamespot.com/a/uploads/original/1574/foo.jpg',
        )
        self.assertIn('gta6-leaks-lucia-jason', GTA6_LEAK_COVER)

    def test_image_max_edge_reads_webp(self):
        from io import BytesIO

        from PIL import Image

        from apps.common.services_blog import MIN_COVER_EDGE, image_max_edge

        buf = BytesIO()
        Image.new('RGB', (300, 168), (10, 20, 30)).save(buf, format='WEBP')
        self.assertLess(image_max_edge(buf.getvalue()), MIN_COVER_EDGE)
        buf2 = BytesIO()
        Image.new('RGB', (1024, 576), (10, 20, 30)).save(buf2, format='WEBP')
        self.assertGreaterEqual(image_max_edge(buf2.getvalue()), MIN_COVER_EDGE)

    def test_linkify_twitter_status_replaces_h2_url(self):
        from apps.common.services_blog import (
            TWITTER_LINK_LABEL,
            format_zoomg_article,
            linkify_twitter_status_html,
        )

        fa_url = (
            'https://twitter.com/StopKilingGames/status/'
            '۲۰۸۹۸۹۲۶۱۵۹۲۳۶۲۲۳۷۵?s=۲۰'
        )
        html = f'<h2 class="blog-h2">{fa_url}</h2>'
        out = linkify_twitter_status_html(html)
        self.assertIn(TWITTER_LINK_LABEL, out)
        self.assertEqual(TWITTER_LINK_LABEL, 'پُست در ایکس')
        self.assertIn('class="blog-x-post"', out)
        self.assertIn(
            'https://twitter.com/StopKilingGames/status/2089892615923622375?s=20',
            out,
        )
        self.assertNotIn('<h2', out)
        self.assertNotIn('توییتر', out)
        self.assertIn('target="_blank"', out)

        wrapped = linkify_twitter_status_html(
            '<p><a href="https://twitter.com/StopKilingGames/status/'
            '2089892615923622375?s=20" target="_blank" rel="noopener noreferrer">'
            'پُست در توییتر</a></p>'
        )
        self.assertIn('class="blog-x-post"', wrapped)
        self.assertIn(TWITTER_LINK_LABEL, wrapped)
        self.assertNotIn('توییتر', wrapped)

        _, _, body = format_zoomg_article(
            'عنوان',
            'پاراگراف اول درباره لیک. https://twitter.com/StopKilingGames/status/2089892615923622375?s=20',
        )
        self.assertIn(TWITTER_LINK_LABEL, body)
        self.assertNotIn('class="blog-h2">https://twitter.com', body)

    def test_page_cover_skips_gamespot_without_http(self):
        from apps.common.services_blog import (
            extract_page_cover,
            page_cover_host_blocked,
        )

        self.assertTrue(
            page_cover_host_blocked(
                'https://www.gamespot.com/articles/blood-of-dawnwalker-boss-guide/'
            )
        )
        self.assertTrue(
            page_cover_host_blocked('https://www.ign.com/articles/foo')
        )
        self.assertFalse(
            page_cover_host_blocked('https://www.gamesradar.com/gta-6-news/')
        )
        with patch('apps.common.services_blog.requests.get') as get:
            self.assertEqual(
                extract_page_cover(
                    'https://www.gamespot.com/articles/star-wars-zero-company-review/'
                ),
                '',
            )
            get.assert_not_called()

    def test_unique_slug_is_persian_news_without_hash(self):
        slug = _crawl_slug_root(
            'GTA 6 واقعی می‌شه؛ خواب و وزن لوسیا و جیسون',
            game_id='ps-gta6',
        )
        self.assertTrue(slug.startswith('خبر-'))
        self.assertIn('gta-6', slug)
        self.assertIn('خواب', slug)
        self.assertIn('وزن', slug)
        self.assertIsNone(re.search(r'-[0-9a-f]{6,}$', slug))
        latin_only = _crawl_slug_root('GTA 6 leak', game_id='ps-gta6')
        self.assertTrue(latin_only.startswith('خبر-'))
        self.assertIn('gta', latin_only)
        self.assertIsNone(re.search(r'-[0-9a-f]{8}$', latin_only))
        p4 = _crawl_slug_root(
            'Persona 4 Revival ماری را از اول می‌آورد',
            game_id='ps-persona-4-revival',
        )
        self.assertTrue(p4.startswith('خبر-persona-4-revival'))
        self.assertIn('ماری', p4)
        self.assertNotIn('93eeaa38', p4)



class BlogCoverRepairTests(TestCase):
    def test_gamespot_empty_cover_uses_related_game_art(self):
        from apps.catalog.models import Game
        from apps.common.models import BlogPost
        from apps.common.services_blog import repair_blog_covers

        Game.objects.create(
            id='ps-the-blood-of-dawnwalker',
            title='The Blood of Dawnwalker',
            title_fa='خون سپیده‌دم',
            console='playstation',
            legal_account=True,
            cover='/covers/ps-the-blood-of-dawnwalker.jpg',
        )
        BlogPost.objects.create(
            slug='dawn-empty',
            source_url='https://www.gamespot.com/articles/blood-of-dawnwalker-boss-guide/',
            title='Boss guide',
            title_fa='راهنما',
            related_game_id='ps-the-blood-of-dawnwalker',
            cover_image='',
            is_published=True,
        )
        with patch('apps.common.services_blog.requests.get') as get:
            summary = repair_blog_covers(limit=10, preserve_media=True)
        get.assert_not_called()
        post = BlogPost.objects.get(slug='dawn-empty')
        self.assertEqual(
            post.cover_image, '/covers/ps-the-blood-of-dawnwalker.jpg'
        )
        self.assertEqual(summary['fixed'], 1)

    def test_unique_slug_increments_on_collision(self):
        from apps.common.models import BlogPost
        from apps.common.services_blog import _crawl_slug_root, _unique_slug

        root = _crawl_slug_root(
            'ماری در Revival', game_id='ps-persona-4-revival'
        )
        BlogPost.objects.create(
            slug=root,
            source_url='https://example.com/marie-a',
            title_fa='a',
            body_fa='b',
        )
        second = _unique_slug(
            'ماری در Revival',
            'https://example.com/marie-b',
            game_id='ps-persona-4-revival',
        )
        self.assertEqual(second, f'{root}-2')
        self.assertTrue(second.startswith('خبر-'))
