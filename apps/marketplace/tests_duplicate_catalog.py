"""Duplicate catalog games from crawl (Yōtei vs Yotei) must collapse."""
from __future__ import annotations

from unittest.mock import patch

from django.test import TestCase

from apps.catalog.models import Game
from apps.catalog.services_dedupe import merge_duplicate_catalog_games, pick_canonical_game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame
from apps.marketplace.scraper.discovery import discover_new_games
from apps.marketplace.telegram_crawl.parse import ParsedGamePost
from apps.marketplace.telegram_crawl.sync import find_or_create_game
from apps.partner.services import find_or_create_game as partner_find_or_create_game


def _game(gid, title):
    return Game.objects.create(
        id=gid,
        title=title,
        title_fa='گست آف یوتی',
        console='playstation',
        platforms=['ps5'],
        legal_account=True,
    )


class MergeDuplicateCatalogTests(TestCase):
    def setUp(self):
        Capacity.objects.get_or_create(
            id=2,
            defaults={'label': 'ظرفیت 2', 'short': '2', 'description': 'c2', 'sort_order': 2},
        )
        self.store = Store.objects.create(
            id='dup-store',
            name='Dup Store',
            name_fa='فروشگاه تکراری',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com',
        )

    def test_merges_yotei_macron_duplicate_and_moves_offer(self):
        keeper = _game('ps-ghost-of-yotei', 'Ghost of Yōtei')
        dup = _game('ps-ghost-of-yotei-2', 'Ghost of Yotei')
        sg = StoreGame.objects.create(store=self.store, game=dup, is_active=True)
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=dup,
            capacity_id=2,
            price=899_000,
            in_stock=True,
        )

        self.assertEqual(pick_canonical_game([keeper, dup]).id, keeper.id)
        rows = merge_duplicate_catalog_games(apply=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['keeper'], 'ps-ghost-of-yotei')
        self.assertEqual(rows[0]['removed'], 'ps-ghost-of-yotei-2')
        self.assertFalse(Game.objects.filter(pk='ps-ghost-of-yotei-2').exists())
        offer = Offer.objects.get(game_id='ps-ghost-of-yotei', store=self.store)
        self.assertEqual(offer.price, 899_000)
        self.assertTrue(offer.in_stock)

    def test_does_not_merge_different_sequels(self):
        _game('ps-fc-25', 'EA Sports FC 25')
        _game('ps-fc-27', 'EA Sports FC 27')
        self.assertEqual(merge_duplicate_catalog_games(apply=True), [])
        self.assertEqual(Game.objects.filter(id__startswith='ps-fc-').count(), 2)

    def test_merges_fc27_standard_edition_into_hub(self):
        keeper = Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
        )
        dup = Game.objects.create(
            id='ps-fc27-standard-edition',
            title='Fc27 Standard Edition',
            title_fa='اف‌سی۲۷ استاندارد ادیشن',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
            description='کشف‌شده از فروشگاه‌ها — Fc27',
        )
        sg = StoreGame.objects.create(store=self.store, game=dup, is_active=True)
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=dup,
            capacity_id=2,
            price=497_500,
            in_stock=True,
        )

        self.assertEqual(pick_canonical_game([keeper, dup]).id, keeper.id)
        rows = merge_duplicate_catalog_games(apply=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['keeper'], 'ps-ea-fc-27')
        self.assertEqual(rows[0]['removed'], 'ps-fc27-standard-edition')
        self.assertFalse(Game.objects.filter(pk='ps-fc27-standard-edition').exists())
        offer = Offer.objects.get(game_id='ps-ea-fc-27', store=self.store)
        self.assertEqual(offer.price, 497_500)

    def test_merges_ea_sports_fc27_ultimate_into_hub(self):
        keeper = Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
        )
        dup = Game.objects.create(
            id='ps-ea-sports-fc-27-ultimate-edition',
            title='EA Sports FC 27 Ultimate Edition',
            title_fa='فیفا ۲۷ آلتیمیت',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
        )
        rows = merge_duplicate_catalog_games(apply=True)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]['keeper'], 'ps-ea-fc-27')
        self.assertEqual(rows[0]['removed'], 'ps-ea-sports-fc-27-ultimate-edition')
        self.assertTrue(Game.objects.filter(pk=keeper.pk).exists())
        self.assertFalse(
            Game.objects.filter(pk='ps-ea-sports-fc-27-ultimate-edition').exists()
        )


class DiscoverySkipsDiacriticDuplicateTests(TestCase):
    @patch('apps.marketplace.scraper.discovery.polite_pause')
    @patch('apps.marketplace.scraper.discovery.search_store')
    def test_does_not_create_second_yotei(self, mock_search, _pause):
        _game('ps-ghost-of-yotei', 'Ghost of Yōtei')
        mock_search.return_value = [
            {'title': {'rendered': 'خرید اکانت قانونی Ghost of Yotei ظرفیت 2'}}
        ]
        created = discover_new_games(store_ids=['hajigame'], max_new=10, log=lambda _m: None)
        self.assertEqual(created, [])
        self.assertEqual(Game.objects.filter(id__contains='ghost-of-yotei').count(), 1)

    @patch('apps.marketplace.scraper.discovery.polite_pause')
    @patch('apps.marketplace.scraper.discovery.search_store')
    def test_does_not_create_fc27_standard_beside_hub(self, mock_search, _pause):
        Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
        )
        mock_search.return_value = [
            {
                'title': {
                    'rendered': 'اکانت قانونی بازی Fc27 Standard Edition ظرفیت سوم اشتراکی'
                }
            }
        ]
        created = discover_new_games(store_ids=['hajigame'], max_new=10, log=lambda _m: None)
        self.assertEqual(created, [])
        self.assertFalse(Game.objects.filter(pk='ps-fc27-standard-edition').exists())
        self.assertEqual(Game.objects.filter(id__contains='fc-27').count(), 1)
        self.assertEqual(Game.objects.filter(id__contains='fc27').count(), 0)


class TelegramFindOrCreateDedupTests(TestCase):
    def test_reuses_macron_catalog_row(self):
        existing = _game('ps-ghost-of-yotei', 'Ghost of Yōtei')
        parsed = ParsedGamePost(title='Ghost of Yotei', console='playstation', platforms=['ps5'])
        game, created = find_or_create_game(parsed)
        self.assertFalse(created)
        self.assertEqual(game.id, existing.id)
        self.assertEqual(Game.objects.filter(id__contains='ghost-of-yotei').count(), 1)


class PartnerFindOrCreateDedupTests(TestCase):
    def test_reuses_macron_catalog_row(self):
        existing = _game('ps-ghost-of-yotei', 'Ghost of Yōtei')
        game = partner_find_or_create_game('Ghost of Yotei', 'playstation')
        self.assertEqual(game.id, existing.id)
        self.assertEqual(Game.objects.filter(id__contains='ghost-of-yotei').count(), 1)
