"""Web store crawler pure helpers (no network)."""
from __future__ import annotations

import html as html_lib
import json
from types import SimpleNamespace

from django.test import SimpleTestCase

from apps.marketplace.scraper.capacity import parse_capacity, parse_capacity_from_title
from apps.marketplace.scraper.http import ascii_url
from apps.marketplace.scraper.matching import (
    has_capacity_signal,
    is_account_search_title,
    is_legal_account_title,
    normalize,
    score_product,
    version_mismatch,
)
from apps.marketplace.scraper.runner import _offers_from_page, _title_from_html, clean_offers
from apps.marketplace.scraper.stores import (
    _clean_price_digits,
    extract_simple_price,
    is_out_of_stock_page,
)


class AsciiUrlTests(SimpleTestCase):
    def test_persian_path_encoded_once(self):
        raw = 'https://game-play-iran.com/فروشگاه/genre/%d8%a7-stellar/'
        out = ascii_url(raw)
        self.assertTrue(out.isascii())
        self.assertIn('/genre/%d8%a7-stellar/', out)
        self.assertNotIn('%25', out)
        self.assertTrue(out.startswith('https://game-play-iran.com/'))


class CapacityParseTests(SimpleTestCase):
    def test_capacity_levels(self):
        self.assertEqual(parse_capacity('ظرفیت 1'), 1)
        self.assertEqual(parse_capacity('capacity-two'), 2)
        self.assertEqual(parse_capacity('اشتراکی'), 3)
        self.assertIsNone(parse_capacity('اجاره بازی'))
        self.assertEqual(parse_capacity('ظرفیت-1-ps5-اختصاصی'), 1)
        self.assertEqual(parse_capacity('ظرفیت-2-ps5'), 2)
        self.assertEqual(parse_capacity('ظرفیت-3-ps5-اختصاصی'), 3)

    def test_capacity_from_title(self):
        self.assertEqual(parse_capacity_from_title('اکانت قانونی ظرفیت دوم'), 2)
        self.assertEqual(parse_capacity_from_title('اکانت فول'), 1)


class MatchingHelperTests(SimpleTestCase):
    def test_normalize_and_legal_title(self):
        self.assertIn('fc', normalize('EA FC 25'))
        self.assertTrue(is_legal_account_title('اکانت قانونی FC 25 ظرفیت 2'))
        self.assertFalse(is_legal_account_title('دیسک فیزیکی FC 25'))

    def test_normalize_folds_latin_diacritics(self):
        self.assertEqual(normalize('Ghost of Yōtei'), normalize('Ghost of Yotei'))
        self.assertEqual(normalize('Pokémon'), normalize('Pokemon'))

    def test_fold_for_catalog_collapses_fc27_editions(self):
        from apps.marketplace.scraper.matching import fold_for_catalog

        hub = fold_for_catalog('EA Sports FC 27')
        self.assertEqual(hub, fold_for_catalog('Fc27 Standard Edition'))
        self.assertEqual(hub, fold_for_catalog('FC 27 Ultimate Edition'))
        self.assertEqual(hub, fold_for_catalog('FIFA 27'))
        self.assertNotEqual(hub, fold_for_catalog('EA Sports FC 25'))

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

    def test_rejects_mk1_definitive_upgrade_dlc_pack(self):
        self.assertFalse(
            is_legal_account_title(
                'اکانت قانونی Mortal Kombat 1 Definitive Edition Upgrade Full DLC'
            )
        )
        self.assertFalse(
            is_legal_account_title(
                'خرید Mortal Kombat 1 Definitive Edition Upgrade ظرفیت 2'
            )
        )
        self.assertTrue(
            is_legal_account_title(
                'اکانت قانونی Mortal Kombat 1 Definitive Edition ظرفیت 2'
            )
        )
        self.assertTrue(
            is_legal_account_title(
                'اکانت قانونی Mortal Kombat 11 Ultimate Full DLC ظرفیت 2'
            )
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

    def test_upgrade_dlc_does_not_score_onto_mk1_hub(self):
        game = SimpleNamespace(
            id='ps-mk1-definitive',
            title='Mortal Kombat 1 Definitive',
            console='playstation',
        )
        scored = score_product(
            {
                'title': {
                    'rendered': (
                        'اکانت قانونی Mortal Kombat 1 Definitive Edition Upgrade Full DLC'
                    )
                }
            },
            game,
        )
        self.assertFalse(scored['legal'])
        self.assertLess(scored['score'], 0)

    def test_mk1_upgrade_dlc_slug_stays_blocked_from_discovery(self):
        from apps.marketplace.scraper.discovery import (
            BLOCKED_DISCOVERY_IDS,
            _make_game_id,
        )

        gid = _make_game_id(
            'Mortal Kombat 1 Definitive Edition Upgrade Full DLC',
            'playstation',
        )
        self.assertEqual(
            gid, 'ps-mortal-kombat-1-definitive-edition-upgrade-full-dlc'
        )
        self.assertIn(gid, BLOCKED_DISCOVERY_IDS)

    def test_capacity_signal(self):
        self.assertTrue(has_capacity_signal('اکانت قانونی FC 25 ظرفیت 2'))
        self.assertTrue(has_capacity_signal('اکانت قانونی اشتراکی'))
        self.assertFalse(has_capacity_signal('اکانت قانونی FC 25'))

    def test_version_mismatch(self):
        reason = version_mismatch('EA Sports FC 25', 'EA Sports FC 26 اکانت قانونی')
        self.assertTrue(reason)

    def test_nba_2k_year_mismatch(self):
        self.assertTrue(
            version_mismatch('NBA 2K26', 'اکانت قانونی NBA 2K25 ظرفیت 2')
        )
        self.assertTrue(
            version_mismatch('NBA 2K26', 'اکانت قانونی NBA ظرفیت 2')
        )
        self.assertIsNone(
            version_mismatch('NBA 2K26', 'اکانت قانونی NBA 2K26 ظرفیت 2')
        )

    def test_modern_warfare_asymmetric_and_sequel(self):
        self.assertTrue(
            version_mismatch(
                'Call of Duty Modern Warfare 4',
                'اکانت قانونی Call of Duty Modern Warfare ظرفیت 1',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Call of Duty Modern Warfare 4',
                'اکانت قانونی Call of Duty Modern Warfare 3 ظرفیت 1',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Call of Duty Modern Warfare 4',
                'اکانت قانونی Call of Duty Modern Warfare 4 ظرفیت 1',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Call of Duty: Modern Warfare 4 2026',
                'اکانت قانونی بازی Call of Duty MW4 ظرفیت سوم اشتراکی PS5',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Call of Duty: Modern Warfare 4 2026',
                'اکانت قانونی Call of Duty MW3 ظرفیت 1',
            )
        )
        shorthand = score_product(
            {
                'title': {
                    'rendered': (
                        'اکانت قانونی بازی Call of Duty MW4 ظرفیت سوم اشتراکی PS5'
                    )
                }
            },
            SimpleNamespace(
                id='ps-call-of-duty-modern-warfare-4-2026',
                title='Call of Duty: Modern Warfare 4 2026',
                console='playstation',
                platforms=['ps5'],
            ),
        )
        self.assertFalse(shorthand['reject_reason'])
        self.assertGreaterEqual(shorthand['score'], 16)
        self.assertGreaterEqual(shorthand['coverage'], 0.65)

    def test_black_ops_glued_number_accepted(self):
        self.assertIsNone(
            version_mismatch(
                'Call of Duty Black Ops 7',
                'اکانت قانونی Call Of Duty Black Ops7 برای PS5',
            )
        )

    def test_black_ops_vs_cold_war(self):
        self.assertTrue(
            version_mismatch(
                'Call of Duty Black Ops 7',
                'اکانت قانونی Call of Duty Black Ops Cold War ظرفیت 2',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Call of Duty Black Ops 7',
                'اکانت قانونی Call of Duty Black Ops 6 ظرفیت 2',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Call of Duty Black Ops 7',
                'اکانت قانونی Call of Duty Black Ops 7 ظرفیت 2',
            )
        )

    def test_ufc_not_treated_as_ea_fc(self):
        # Must not share the FC edition key (UFC ≠ EA FC)
        self.assertIsNone(
            version_mismatch(
                'EA Sports FC 27',
                'اکانت قانونی EA Sports UFC 5 برای PS5',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'EA Sports FC 25',
                'اکانت قانونی 25 EA SPORTS FC استاندارد ظرفیت 3',
            )
        )

    def test_fc_trademark_year_still_matches(self):
        # GameplayIran: "EA SPORTS FC™ 27" — ™ must not become "tm" and drop year 27
        title = 'اکانت قانونی ظرفیتی بازی EA SPORTS FC™ 27 Standard Edition'
        self.assertIsNone(version_mismatch('EA Sports FC 27', title))
        fc = SimpleNamespace(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            console='playstation',
            platforms=['ps5'],
        )
        meta = score_product({'name': title}, fc)
        self.assertFalse(meta.get('reject_reason'), meta)
        self.assertGreaterEqual(meta.get('coverage') or 0, 0.65)
        self.assertGreaterEqual(meta.get('score') or 0, 16)

    def test_variation_ps5_attr_not_bound_to_xbox_game(self):
        from apps.marketplace.scraper.matching import console_mismatch

        xbox = SimpleNamespace(
            id='xb-starfield',
            title='Starfield',
            console='xbox',
            platforms=['xbox'],
        )
        title = 'اکانت قانونی ظرفیتی بازی Starfield'
        self.assertIsNone(console_mismatch(xbox, title))
        self.assertTrue(
            console_mismatch(xbox, title, extra='ظرفیت-1-ps5-اختصاصی')
        )

    def test_battlefield_sequel_mismatch(self):
        # Live bug: parsconsole BF1 Revolution was scored onto BF6
        self.assertTrue(
            version_mismatch(
                'Battlefield 6',
                'خرید و قیمت اکانت قانونی بازیب Battlefield 1 Revolution رای Ps5 و Ps4',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Battlefield 6',
                'اکانت قانونی Battlefield 2042 ظرفیت 2',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Battlefield 6',
                'اکانت قانونی بتلفیلد ۱ ظرفیت ۳',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Battlefield 6',
                'اکانت قانونی Battlefield 6 ظرفیت 3',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Battlefield 6',
                'اکانت قانونی بتلفیلد ۶ ظرفیت سوم',
            )
        )

    def test_borderlands_stem_fallback(self):
        self.assertTrue(
            version_mismatch(
                'Borderlands 4',
                'اکانت قانونی Borderlands 3 ظرفیت 2',
            )
        )
        self.assertIsNone(
            version_mismatch(
                'Borderlands 4',
                'اکانت قانونی Borderlands 4 ظرفیت 2',
            )
        )

    def test_resident_evil_village_is_re8(self):
        self.assertIsNone(
            version_mismatch(
                'Resident Evil Village',
                'بازی Resident Evil 8 Village Gold Edition اکانت قانونی PS4 , PS5',
            )
        )
        self.assertTrue(
            version_mismatch(
                'Resident Evil Village',
                'اکانت قانونی بازی Resident Evil 3 برای PS4',
            )
        )

    def test_ps4_and_5_not_ps4_only(self):
        from apps.marketplace.scraper.matching import console_mismatch

        game = SimpleNamespace(
            id='ps-tlou',
            title='The Last of Us Part I',
            console='playstation',
            platforms=['ps5'],
        )
        self.assertIsNone(
            console_mismatch(
                game, 'اکانت قانونی The Last Of Us Part 1 Remastered ps4&5'
            )
        )

    def test_console_mismatch_ps5_vs_ps4_only(self):
        from apps.marketplace.scraper.matching import console_mismatch

        game = SimpleNamespace(
            id='ps-nba',
            title='NBA 2K26',
            console='playstation',
            platforms=['ps5'],
        )
        self.assertTrue(
            console_mismatch(game, 'اکانت قانونی NBA 2K26 فقط PS4 ظرفیت 2')
        )
        self.assertIsNone(
            console_mismatch(game, 'اکانت قانونی NBA 2K26 PS5 ظرفیت 2')
        )
        self.assertIsNone(
            console_mismatch(game, 'اکانت قانونی NBA 2K26 ظرفیت 2')
        )

    def test_score_rejects_wrong_2k_and_cod_links(self):
        nba = SimpleNamespace(
            id='ps-nba-2k26',
            title='NBA 2K26',
            console='playstation',
            platforms=['ps5'],
        )
        wrong_2k = score_product(
            {'title': {'rendered': 'اکانت قانونی NBA 2K25 ظرفیت 2'}},
            nba,
        )
        self.assertTrue(wrong_2k['reject_reason'])
        self.assertLess(wrong_2k['score'], 0)

        mw4 = SimpleNamespace(
            id='ps-cod-mw4',
            title='Call of Duty Modern Warfare 4',
            console='playstation',
            platforms=['ps5'],
        )
        bare_mw = score_product(
            {
                'title': {
                    'rendered': 'اکانت قانونی Call of Duty Modern Warfare ظرفیت 1'
                }
            },
            mw4,
        )
        self.assertTrue(bare_mw['reject_reason'])

        bo7 = SimpleNamespace(
            id='ps-cod-bo7',
            title='Call of Duty Black Ops 7',
            console='playstation',
            platforms=['ps5'],
        )
        cold = score_product(
            {
                'title': {
                    'rendered': (
                        'اکانت قانونی Call of Duty Black Ops Cold War ظرفیت 2'
                    )
                }
            },
            bo7,
        )
        self.assertTrue(cold['reject_reason'])

    def test_score_prefers_capacity_over_steelbook(self):
        game = SimpleNamespace(
            id='xb-senua',
            title="Senua's Saga: Hellblade II",
            console='xbox',
            platforms=['xbox'],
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

    def test_simple_price_skips_snappay_installment(self):
        html = (
            '<div class="entry-summary"><h1>اکانت قانونی</h1></div>'
            '<div class="mweb-price-wrapper"><p class="price single_price">'
            '<span class="woocommerce-Price-amount amount">'
            '<bdi>3,890,000&nbsp;<span>تومان</span></bdi></span></p></div>'
            '<button>افزودن به سبد</button>'
            '<div class="snapppay-widget"><span class="woocommerce-Price-amount amount">'
            '<bdi>972,500&nbsp;تومان</bdi></span></div>'
        )
        self.assertEqual(extract_simple_price(html), 3_890_000)

    def test_simple_price_keeps_sku_above_twelve_million(self):
        html = (
            '<p class="price single_price">'
            '<del><span class="woocommerce-Price-amount amount">'
            '<bdi>16,900,000 تومان</bdi></span></del>'
            '<ins><span class="woocommerce-Price-amount amount">'
            '<bdi>15,900,000 تومان</bdi></span></ins></p>'
            '<div class="snapppay-widget"><span class="woocommerce-Price-amount amount">'
            '<bdi>3,975,000</bdi></span></div>'
        )
        self.assertEqual(extract_simple_price(html), 15_900_000)

    def test_simple_price_ignores_related_product_when_summary_is_zero(self):
        html = (
            '<div class="entry-summary"><span class="price">'
            '<span class="woocommerce-Price-amount amount">'
            '<bdi>0&nbsp;تومان</bdi></span></span></div>'
            '<div class="product-info"><h3>بازی God of War</h3>'
            '<span class="woocommerce-Price-amount amount">'
            '<bdi>699,000&nbsp;تومان</bdi></span></div>'
        )
        self.assertIsNone(extract_simple_price(html))


class OffersFromPageTests(SimpleTestCase):
    def setUp(self):
        self.game = SimpleNamespace(
            id='xb-senua',
            title="Senua's Saga: Hellblade II",
            console='xbox',
            platforms=['xbox'],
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

    def test_rejects_wrong_franchise_year_on_page(self):
        game = SimpleNamespace(
            id='ps-nba-2k26',
            title='NBA 2K26',
            console='playstation',
            platforms=['ps5'],
        )
        html = (
            '<html><div class="entry-summary">'
            '<h1>اکانت قانونی NBA 2K25 ظرفیت 2</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount amount">'
            '<bdi>1,250,000</bdi></span></p></div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='halagame',
            link='https://example.com/nba25',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('version mismatch' in m for m in self.logs))

    def test_rejects_cold_war_page_for_black_ops_7(self):
        game = SimpleNamespace(
            id='ps-bo7',
            title='Call of Duty Black Ops 7',
            console='playstation',
            platforms=['ps5'],
        )
        html = (
            '<html><div class="entry-summary">'
            '<h1>اکانت قانونی Call of Duty Black Ops Cold War ظرفیت 2</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount amount">'
            '<bdi>900,000</bdi></span></p></div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='halagame',
            link='https://example.com/coldwar',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('version mismatch' in m for m in self.logs))

    def test_gta6_legal_variations_not_gta_v(self):
        game = SimpleNamespace(
            id='ps-gta6',
            title='Grand Theft Auto VI',
            console='playstation',
            platforms=['ps5'],
        )
        variations = [
            {
                'is_in_stock': True,
                'display_price': 2_500_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت-اول'},
            },
            {
                'is_in_stock': True,
                'display_price': 8_498_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت-دوم'},
            },
            {
                'is_in_stock': True,
                'display_price': 3_998_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت-سوم'},
            },
            {
                'is_in_stock': True,
                'display_price': 15_300_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت-کامل'},
            },
        ]
        encoded = html_lib.escape(json.dumps(variations), quote=True)
        html = (
            '<html><div class="entry-summary">'
            '<h1>خرید اکانت قانونی GTA 6 برای ps5</h1>'
            '<p class="stock in-stock">موجود</p>'
            f'<form data-product_variations="{encoded}"></form>'
            '</div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='yungcenter',
            link='https://yungcenter.com/product/gta-6-ps5/',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        cleaned = clean_offers(found)
        by_cap = {int(o['capacity']): int(o['price']) for o in cleaned}
        self.assertEqual(by_cap.get(1), 2_500_000)
        self.assertEqual(by_cap.get(2), 8_498_000)
        self.assertEqual(by_cap.get(3), 3_998_000)

        gta_v = (
            '<html><h1>اکانت قانونی grand theft auto gta v ps4&amp;ps5</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount">'
            '1,200,000</span></p></html>'
        )
        self.logs.clear()
        rejected = _offers_from_page(
            game=game,
            store_id='yungcenter',
            link='https://yungcenter.com/product/gta-v/',
            title='stale',
            html=gta_v,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(rejected, [])
        self.assertTrue(any('version mismatch' in m for m in self.logs))

    def test_halagame_console_attr_still_yields_capacity(self):
        # Live HalaGame attrs say «کنسول PS5» + ظرفیت — not a console SKU.
        game = SimpleNamespace(
            id='ps-batman-arkham-knight',
            title='Batman Arkham Knight',
            console='playstation',
            platforms=['ps5'],
        )
        variations = [
            {
                'is_in_stock': True,
                'is_purchasable': True,
                'display_price': 333_000,
                'attributes': {
                    'attribute_platform': 'کنسول من PS5 هست ظرفیت سوم',
                },
            },
            {
                'is_in_stock': True,
                'is_purchasable': True,
                'display_price': 360_000,
                'attributes': {
                    'attribute_platform': 'کنسول PS5 ظرفیت سوم اجاره 10 روزه',
                },
            },
        ]
        encoded = html_lib.escape(json.dumps(variations), quote=True)
        html = (
            '<html><div class="entry-summary">'
            '<h1>اکانت قانونی Batman Arkham Knight</h1>'
            '<p class="stock in-stock">موجود</p>'
            f'<form data-product_variations="{encoded}"></form>'
            '</div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='halagame',
            link='https://halagame.ir/product/batman-arkham-collection/',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        by_cap = {int(o['capacity']): int(o['price']) for o in found}
        self.assertEqual(by_cap, {3: 333_000})

    def test_dawnwalker_h1_account_title_tag_legal_yields_caps(self):
        """Dragon-shop style: H1 is «اکانت بازی», قانونی only in <title>."""
        game = SimpleNamespace(
            id='ps-the-blood-of-dawnwalker',
            title='The Blood of Dawnwalker',
            console='playstation',
            platforms=['ps5'],
        )
        variations = [
            {
                'is_in_stock': True,
                'display_price': 2_500_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت 2 (آنلاین و آفلاین)'},
            },
            {
                'is_in_stock': True,
                'display_price': 3_200_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت 3 اختصاصی (آنلاین)'},
            },
        ]
        encoded = html_lib.escape(json.dumps(variations), quote=True)
        html = (
            '<html><head><title>خرید بازی The Blood of Dawnwalker اکانت قانونی '
            'PS5 با بهترین قیمت</title></head>'
            '<div class="entry-summary">'
            '<h1>اکانت بازی The Blood of Dawnwalker برای PS5</h1>'
            '<p class="stock in-stock">موجود</p>'
            f'<form data-product_variations="{encoded}"></form>'
            '</div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='dragonshop',
            link='https://dragon-shop.ir/product/dawnwalker-account/',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        by_cap = {int(o['capacity']): int(o['price']) for o in found}
        self.assertEqual(by_cap, {2: 2_500_000, 3: 3_200_000})

    def test_dawnwalker_account_bazi_h1_without_title_tag_legal(self):
        """Live Dragon Shop: H1 and <title> are «اکانت بازی», not «قانونی»."""
        game = SimpleNamespace(
            id='ps-the-blood-of-dawnwalker',
            title='The Blood of Dawnwalker',
            console='playstation',
            platforms=['ps5'],
        )
        variations = [
            {
                'is_in_stock': True,
                'display_price': 2_500_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت 2 (آنلاین و آفلاین)'},
            },
            {
                'is_in_stock': True,
                'display_price': 3_200_000,
                'attributes': {'attribute_pa_zarfiat': 'ظرفیت 3 اختصاصی (آنلاین)'},
            },
        ]
        encoded = html_lib.escape(json.dumps(variations), quote=True)
        html = (
            '<html><head><title>خرید اکانت بازی The Blood of Dawnwalker برای PS5'
            '</title></head>'
            '<div class="entry-summary">'
            '<h1>اکانت بازی The Blood of Dawnwalker برای PS5</h1>'
            '<p class="stock in-stock">موجود</p>'
            f'<form data-product_variations="{encoded}"></form>'
            '</div></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='dragonshop',
            link='https://dragon-shop.ir/product/dawnwalker-account/',
            title='stale',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        by_cap = {int(o['capacity']): int(o['price']) for o in found}
        self.assertEqual(by_cap, {2: 2_500_000, 3: 3_200_000})

    def test_dawnwalker_disk_rejected_even_if_title_spams_legal(self):
        game = SimpleNamespace(
            id='ps-the-blood-of-dawnwalker',
            title='The Blood of Dawnwalker',
            console='playstation',
            platforms=['ps5'],
        )
        html = (
            '<html><head><title>خرید دیسک بازی The Blood of Dawnwalker اکانت قانونی'
            '</title></head>'
            '<h1>دیسک بازی The Blood of Dawnwalker برای PS5</h1>'
            '<p class="price"><span class="woocommerce-Price-amount">'
            '16,480,000</span></p></html>'
        )
        found = _offers_from_page(
            game=game,
            store_id='nakhlmarket',
            link='https://nakhlmarket.com/product/the-blood-of-dawnwalker-ps5-disk/',
            title='stale legal',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('not legal-account' in m for m in self.logs))

    def test_steelbook_h1_still_rejected_when_title_tag_says_legal(self):
        html = (
            '<html><head><title>اکانت قانونی Hellblade II Steelbook Edition</title>'
            '</head><h1>Senua\'s Saga: Hellblade II Steelbook Edition</h1>'
            '<p class="price"><span class="woocommerce-Price-amount">'
            '1,200,000</span></p></html>'
        )
        found = _offers_from_page(
            game=self.game,
            store_id='halagame',
            link='https://example.com/steelbook-title',
            title='اکانت قانونی Hellblade II ظرفیت 2',
            html=html,
            product=None,
            cfg=self.cfg,
            emit=self._emit,
        )
        self.assertEqual(found, [])
        self.assertTrue(any('not legal-account' in m for m in self.logs))


class DawnwalkerSearchCandidateTests(SimpleTestCase):
    def setUp(self):
        self.game = SimpleNamespace(
            id='ps-the-blood-of-dawnwalker',
            title='The Blood of Dawnwalker',
            console='playstation',
            platforms=['ps5'],
        )

    def test_account_card_without_legal_word_is_search_candidate(self):
        product = {
            'title': {'rendered': 'اکانت بازی The Blood of Dawnwalker برای PS5'},
            'link': 'https://dragon-shop.ir/product/dawnwalker-account/',
        }
        meta = score_product(product, self.game)
        self.assertFalse(meta.get('reject_reason'))
        self.assertTrue(is_account_search_title(meta['title']))
        self.assertGreaterEqual(meta.get('coverage') or 0, 0.65)
        self.assertGreaterEqual(meta.get('score') or 0, 16)

    def test_disk_card_is_not_search_candidate(self):
        product = {
            'title': {
                'rendered': 'دیسک بازی Blood of the Dawnwalker برای PS5',
            },
            'link': 'https://dragon-shop.ir/product/dawnwalker-disk/',
        }
        meta = score_product(product, self.game)
        self.assertFalse(is_legal_account_title(meta['title']))
        self.assertFalse(is_account_search_title(meta['title']))

    def test_capacity_only_account_without_legal_is_not_ingested(self):
        html = (
            '<html><head><title>اکانت ظرفیتی The Blood of Dawnwalker'
            '</title></head>'
            '<h1>اکانت ظرفیتی The Blood of Dawnwalker</h1>'
            '<p class="stock in-stock">موجود</p>'
            '<p class="price"><span class="woocommerce-Price-amount">'
            '6,700,000</span></p></html>'
        )
        found = _offers_from_page(
            game=self.game,
            store_id='xgames',
            link='https://xgamesstore.org/product/the-blood-of-dawnwalker/',
            title='اکانت ظرفیتی The Blood of Dawnwalker',
            html=html,
            product=None,
            cfg={'store_api': None},
            emit=lambda _m: None,
        )
        self.assertEqual(found, [])


class DiscoveryDedupTests(SimpleTestCase):
    def test_yotei_macron_shares_slug_and_match(self):
        from apps.marketplace.scraper.discovery import (
            _make_game_id,
            _title_matches_existing,
            _unique_discovery_queries,
        )

        self.assertEqual(
            _make_game_id('Ghost of Yōtei', 'playstation'),
            _make_game_id('Ghost of Yotei', 'playstation'),
        )
        existing = [SimpleNamespace(title='Ghost of Yōtei')]
        self.assertIsNotNone(_title_matches_existing('Ghost of Yotei', existing))
        queries = _unique_discovery_queries()
        self.assertEqual(len(queries), len(set(normalize(q) for q in queries)))
        self.assertLess(len(queries), 5)
