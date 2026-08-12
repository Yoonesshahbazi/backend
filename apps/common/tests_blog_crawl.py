"""Blog / trusted-site crawler pure helpers (no network)."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.common.services_blog import (
    _escape_html,
    _first_image,
    _split_paragraphs,
    _strip_html,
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
