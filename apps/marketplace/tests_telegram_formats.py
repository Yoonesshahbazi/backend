"""Extra Telegram parse formats: Game Paradise + PSN Stars + sync helpers."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.marketplace.telegram_crawl.fetch import TgPost
from apps.marketplace.telegram_crawl.parse import (
    CapOffer,
    _collapse_offers,
    _parse_gp_format,
    _parse_psn_stars_format,
    parse_game_post,
)
from apps.marketplace.telegram_crawl.sync import _make_game_id, _store_id_for_username, normalize_username


GP_SAMPLE = """
⚡
EA Sports FC 25
⚡
Z2
🎮
➡️
2,189
Z3
🎮
➡️
1,450
"""

PSN_SAMPLE = """
UFC 5 Deluxe
Z1 5:700T
Z2 4:800T
Z3 5:650T
"""


class GameParadiseParseTests(SimpleTestCase):
    def test_gp_multiline_prices(self):
        offers = _parse_gp_format(GP_SAMPLE)
        caps = {o.capacity: o.price for o in offers if o.in_stock}
        self.assertEqual(caps.get(2), 2_189_000)
        self.assertEqual(caps.get(3), 1_450_000)

    def test_parse_game_post_gp_title(self):
        post = TgPost(1, GP_SAMPLE, '', '', '')
        parsed = parse_game_post(post)
        self.assertIsNotNone(parsed)
        self.assertIn('FC 25', parsed.title)


class PsnStarsParseTests(SimpleTestCase):
    def test_psn_line_format(self):
        offers = _parse_psn_stars_format(PSN_SAMPLE)
        self.assertEqual(len(offers), 3)
        by_cap = {o.capacity: o for o in offers}
        self.assertEqual(by_cap[1].platform, 'ps5')
        self.assertEqual(by_cap[1].price, 700_000)
        self.assertEqual(by_cap[2].platform, 'ps4')
        self.assertEqual(by_cap[2].price, 800_000)


class CollapseAndSyncHelperTests(SimpleTestCase):
    def test_collapse_prefers_ps5(self):
        offers = [
            CapOffer(1, 100_000, True, 'ps4'),
            CapOffer(1, 200_000, True, 'ps5'),
        ]
        console, platforms, collapsed = _collapse_offers(offers)
        self.assertEqual(console, 'playstation')
        self.assertEqual(platforms, ['ps4', 'ps5'])
        self.assertEqual(collapsed[0].platform, 'ps5')
        self.assertEqual(collapsed[0].price, 200_000)

    def test_normalize_username(self):
        self.assertEqual(normalize_username('@OVERLORDZONE'), 'OVERLORDZONE')
        self.assertEqual(normalize_username('https://t.me/coremega_game'), 'coremega_game')

    def test_store_and_game_ids(self):
        self.assertEqual(_store_id_for_username('OVERLORDZONE'), 'tg-overlordzone')
        self.assertTrue(_make_game_id('Lost in Random', 'playstation').startswith('ps-'))
        self.assertTrue(_make_game_id('Halo', 'xbox').startswith('xb-'))
