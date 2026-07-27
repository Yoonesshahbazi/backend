"""Web store crawler pure helpers (no network)."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.marketplace.scraper.capacity import parse_capacity, parse_capacity_from_title
from apps.marketplace.scraper.matching import (
    is_legal_account_title,
    normalize,
    version_mismatch,
)
from apps.marketplace.scraper.runner import clean_offers
from apps.marketplace.scraper.stores import (
    _clean_price_digits,
    is_out_of_stock_page,
)


class CapacityParseTests(SimpleTestCase):
    def test_capacity_levels(self):
        self.assertEqual(parse_capacity('ظرفیت 1'), 1)
        self.assertEqual(parse_capacity('capacity-two'), 2)
        self.assertEqual(parse_capacity('اشتراکی'), 3)
        self.assertIsNone(parse_capacity('اجاره بازی'))

    def test_capacity_from_title(self):
        self.assertEqual(parse_capacity_from_title('اکانت قانونی ظرفیت دوم'), 2)
        self.assertEqual(parse_capacity_from_title('اکانت فول'), 1)


class MatchingHelperTests(SimpleTestCase):
    def test_normalize_and_legal_title(self):
        self.assertIn('fc', normalize('EA FC 25'))
        self.assertTrue(is_legal_account_title('اکانت قانونی FC 25 ظرفیت 2'))
        self.assertFalse(is_legal_account_title('دیسک فیزیکی FC 25'))

    def test_version_mismatch(self):
        reason = version_mismatch('EA Sports FC 25', 'EA Sports FC 26 اکانت قانونی')
        self.assertTrue(reason)


class CleanOffersTests(SimpleTestCase):
    def test_filters_junk_and_keeps_cheapest(self):
        offers = [
            {
                'store_id': 'a',
                'capacity': 2,
                'price': 200_000,
                'product_title': 'اکانت قانونی Game',
            },
            {
                'store_id': 'a',
                'capacity': 2,
                'price': 150_000,
                'product_title': 'اکانت قانونی Game',
            },
            {
                'store_id': 'a',
                'capacity': 2,
                'price': 100_000,
                'product_title': 'کنسول پلی استیشن',
            },
            {
                'store_id': 'b',
                'capacity': 9,
                'price': 100_000,
                'product_title': 'اکانت قانونی',
            },
        ]
        cleaned = clean_offers(offers)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned[0]['price'], 150_000)


class StoreHtmlHelperTests(SimpleTestCase):
    def test_clean_price_digits(self):
        self.assertEqual(_clean_price_digits('1,250,000'), 1_250_000)
        self.assertIsNone(_clean_price_digits('99'))

    def test_out_of_stock_page(self):
        self.assertTrue(is_out_of_stock_page('<p class="stock out-of-stock">ناموجود</p>'))
        self.assertFalse(is_out_of_stock_page('<p class="stock in-stock">موجود</p>'))
