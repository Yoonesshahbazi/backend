"""Tests for Telegram shop post parsing (GP / PSN / Overlord Zone)."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.marketplace.telegram_crawl.fetch import TgPost
from apps.marketplace.telegram_crawl.parse import (
    _parse_overlord_format,
    is_game_account_post,
    parse_game_post,
    parse_price_thousands,
)


OVERLORD_SAMPLE = """
◾️
Lost in Random
ریجن : 2
ظرفیت 1
🔸
149.000
🔸
4
ظرفیت 1
🔹
199.000
🔹
5
ظرفیت 2
🔸
299.000
🔸
4
ظرفیت 2
🔹
399.000
🔹
5
ظرفیت
3
🔺
249.000
🔺
5
💬
@OVER_IORD
"""

OVERLORD_SPLIT_PRICE = """
#اکانت_قانونی
it takes two
ظرفیت 2 :
🔸
530
.000
🔸
4
🔹
ظرفیت 2 :
🔹
1
.750.000
🔹
5
🔺
ظرفیت
3 :
🔺
599.000
🔺
"""


class PriceParseTests(SimpleTestCase):
    def test_dotted_toman_kept_as_full_amount(self):
        self.assertEqual(parse_price_thousands('149.000'), 149_000)
        self.assertEqual(parse_price_thousands('1.750.000'), 1_750_000)

    def test_short_thousands_multiplied(self):
        self.assertEqual(parse_price_thousands('1200'), 1_200_000)


class OverlordParseTests(SimpleTestCase):
    def test_is_game_account_post_detects_capacity_word(self):
        self.assertTrue(is_game_account_post(OVERLORD_SAMPLE))
        self.assertFalse(is_game_account_post('نرخ دلار در حال افزایش است.'))

    def test_parse_overlord_offers_with_ps4_and_ps5(self):
        offers = _parse_overlord_format(OVERLORD_SAMPLE)
        self.assertGreaterEqual(len(offers), 5)
        by_key = {(o.capacity, o.platform): o.price for o in offers}
        self.assertEqual(by_key[(1, 'ps4')], 149_000)
        self.assertEqual(by_key[(1, 'ps5')], 199_000)
        self.assertEqual(by_key[(3, 'ps5')], 249_000)

    def test_split_price_fragments_joined(self):
        offers = _parse_overlord_format(OVERLORD_SPLIT_PRICE)
        by_key = {(o.capacity, o.platform): o.price for o in offers}
        self.assertEqual(by_key[(2, 'ps4')], 530_000)
        self.assertEqual(by_key[(2, 'ps5')], 1_750_000)
        self.assertEqual(by_key[(3, 'ps5')], 599_000)

    def test_parse_game_post_collapses_to_ps5_per_capacity(self):
        post = TgPost(message_id=1, text=OVERLORD_SAMPLE, html='', photo_url='', post_url='')
        parsed = parse_game_post(post)
        self.assertIsNotNone(parsed)
        self.assertEqual(parsed.title, 'Lost in Random')
        self.assertIn('ps5', parsed.platforms)
        self.assertIn('ps4', parsed.platforms)
        caps = {o.capacity: o for o in parsed.offers}
        self.assertEqual(caps[1].price, 199_000)
        self.assertEqual(caps[1].platform, 'ps5')
        self.assertEqual(caps[3].price, 249_000)
