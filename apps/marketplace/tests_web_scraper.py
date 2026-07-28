"""Web store crawler pure helpers (no network)."""
from __future__ import annotations

from types import SimpleNamespace

from django.test import SimpleTestCase

from apps.marketplace.scraper.capacity import parse_capacity, parse_capacity_from_title
from apps.marketplace.scraper.matching import (
    has_capacity_signal,
    is_legal_account_title,
    normalize,
    score_product,
    version_mismatch,
)
from apps.marketplace.scraper.runner import _offers_from_page, _title_from_html, clean_offers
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

    def test_rejects_steelbook_even_with_legal_phrase(self):
        self.assertFalse(
            is_legal_account_title('اکانت قانونی Hellblade II Steelbook Edition')
        )
        self.assertFalse(
            is_legal_account_title('خرید استیل بوک Senua\'s Saga: Hellblade II')
        )
        self.assertFalse(
            is_legal_account_title('اکانت قانونی بازی X نسخه فیزیکی')
        )
        self.assertFalse(
            is_legal_account_title('آرت بوک بازی لست آف آس The Last of Us Part II')
        )

    def test_lost_and_ghost_not_rejected_as_ost(self):
        self.assertTrue(
            is_legal_account_title(
                "خرید اکانت قانونی Tom Clancy's Ghost Recon Breakpoint ظرفیت 2"
            )
        )
        self.assertTrue(
            is_legal_account_title(
                'اکانت قانونی Prince of Persia The Lost Crown ظرفیت 2'
            )
        )

    def test_capacity_signal(self):
        self.assertTrue(has_capacity_signal('اکانت قانونی FC 25 ظرفیت 2'))
        self.assertTrue(has_capacity_signal('اکانت قانونی اشتراکی'))
        self.assertFalse(has_capacity_signal('اکانت قانونی FC 25'))

    def test_version_mismatch(self):
        reason = version_mismatch('EA Sports FC 25', 'EA Sports FC 26 اکانت قانونی')
        self.assertTrue(reason)

    def test_score_prefers_capacity_over_steelbook(self):
        game = SimpleNamespace(
            id='xb-senua',
            title="Senua's Saga: Hellblade II",
            console='xbox',
        )
        legal = score_product(
            {
                'title': {
                    'rendered': 'اکانت قانونی Senua\'s Saga: Hellblade II ظرفیت 2'
                }
            },
            game,
        )
        steel = score_product(
            {
                'title': {
                    'rendered': "Senua's Saga: Hellblade II Steelbook Edition"
                }
            },
            game,
        )
        self.assertTrue(legal['legal'])
        self.assertFalse(steel['legal'])
        self.assertGreater(legal['score'], steel['score'])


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
                'store_id': 'a',
                'capacity': 2,
                'price': 90_000,
                'product_title': 'اکانت قانونی Game Steelbook',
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


class OffersFromPageTests(SimpleTestCase):
    def setUp(self):
        self.game = SimpleNamespace(
            id='xb-senua',
            title="Senua's Saga: Hellblade II",
            console='xbox',
        )
        self.cfg = {'store_api': None}
        self.logs: list[str] = []

    def _emit(self, msg: str) -> None:
        self.logs.append(msg)

    def test_rejects_steelbook_page(self):
        html = (
            '<html><h1>Senua\'s Saga: Hellblade II Steelbook Edition</h1>'
            '<p class="price"><span class="woocommerce-Price-amount">'
            '1,200,000</span></p></html>'
        )
        found = _offers_from_page(
            game=self.game,
            store_id='halagame',
            link='https://example.com/steelbook',
            title='اکانت قانونی Hellblade II ظرفیت 2',  # stale known title
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('not legal-account' in m for m in self.logs))

    def test_requires_capacity_no_default_three(self):
        html = (
            '<html><div class="entry-summary">'
            '<h1>اکانت قانونی Senua\'s Saga: Hellblade II</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount amount">'
            '<bdi>1,250,000</bdi></span></p></div></html>'
        )
        found = _offers_from_page(
            game=self.game,
            store_id='halagame',
            link='https://example.com/legal',
            title='اکانت قانونی Senua\'s Saga: Hellblade II',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('no capacity' in m for m in self.logs))

    def test_parses_capacity_from_legal_title_last(self):
        html = (
            '<html><div class="entry-summary">'
            '<h1>اکانت قانونی Senua\'s Saga: Hellblade II ظرفیت 2</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount amount">'
            '<bdi>1,250,000</bdi></span></p></div></html>'
        )
        found = _offers_from_page(
            game=self.game,
            store_id='halagame',
            link='https://example.com/cap2',
            title='wrong stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0]['capacity'], 2)
        self.assertIn('اکانت قانونی', found[0]['product_title'])
        self.assertTrue(_title_from_html(html).startswith('اکانت قانونی'))
