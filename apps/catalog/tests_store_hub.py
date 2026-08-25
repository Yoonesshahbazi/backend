"""Store hub list: only that store's games, prices, and card offers."""
from __future__ import annotations

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame


def _offer_store_id(best):
    return (best or {}).get('storeId') or (best or {}).get('store_id')


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class StoreHubGameListTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Capacity.objects.get_or_create(
            id=2,
            defaults={
                'label': 'Hybrid',
                'short': '2',
                'description': 'c2',
                'sort_order': 2,
            },
        )
        self.haji = Store.objects.create(
            id='hajigame',
            name='HajiGame',
            name_fa='حاجی گیم',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://hajigame.ir/',
        )
        self.gi = Store.objects.create(
            id='gameplayiran',
            name='GameplayIran',
            name_fa='گیم پلی ایران',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://game-play-iran.com/',
        )
        self.shared = Game.objects.create(
            id='ps-shared-hub',
            title='Shared Title',
            title_fa='مشترک',
            console='playstation',
            platforms=['ps5'],
        )
        self.haji_only = Game.objects.create(
            id='ps-haji-only',
            title='Haji Only Cheap',
            title_fa='فقط حاجی',
            console='playstation',
            platforms=['ps5'],
        )
        self.gi_only = Game.objects.create(
            id='ps-gi-only',
            title='GI Only',
            title_fa='فقط گیم‌پلی',
            console='playstation',
            platforms=['ps5'],
        )
        self._stock(self.haji, self.shared, 100_000)
        self._stock(self.gi, self.shared, 2_000_000)
        self._stock(self.haji, self.haji_only, 90_000)
        self._stock(self.gi, self.gi_only, 500_000)

    def _stock(self, store, game, price):
        sg = StoreGame.objects.create(store=store, game=game, is_active=True)
        Offer.objects.create(
            store_game=sg,
            store=store,
            game=game,
            capacity_id=2,
            price=price,
            in_stock=True,
        )

    def test_gameplayiran_hub_excludes_hajigame_only_titles(self):
        res = self.client.get(
            '/api/v1/games/',
            {'store': 'gameplayiran', 'store_kind': 'online', 'page_size': 50},
        )
        self.assertEqual(res.status_code, 200)
        rows = res.json().get('results') or []
        ids = [r['id'] for r in rows]
        self.assertIn('ps-shared-hub', ids)
        self.assertIn('ps-gi-only', ids)
        self.assertNotIn('ps-haji-only', ids)

    def test_store_hub_best_offer_is_that_store_not_market_cheapest(self):
        res = self.client.get(
            '/api/v1/games/',
            {'store': 'gameplayiran', 'store_kind': 'online', 'page_size': 50},
        )
        rows = {r['id']: r for r in res.json().get('results') or []}
        shared = rows['ps-shared-hub']
        best = shared.get('bestOffer') or shared.get('best_offer')
        self.assertEqual(_offer_store_id(best), 'gameplayiran')
        self.assertEqual(best.get('price'), 2_000_000)
        self.assertEqual(shared.get('offerCount') or shared.get('offer_count'), 1)

    def test_store_hub_sorts_by_that_store_price(self):
        res = self.client.get(
            '/api/v1/games/',
            {'store': 'gameplayiran', 'store_kind': 'online', 'page_size': 50},
        )
        ids = [r['id'] for r in res.json().get('results') or []]
        self.assertLess(ids.index('ps-gi-only'), ids.index('ps-shared-hub'))

    def test_hajigame_hub_excludes_gameplayiran_only_titles(self):
        res = self.client.get(
            '/api/v1/games/',
            {'storeId': 'hajigame', 'store_kind': 'online', 'page_size': 50},
        )
        ids = [r['id'] for r in res.json().get('results') or []]
        self.assertIn('ps-haji-only', ids)
        self.assertIn('ps-shared-hub', ids)
        self.assertNotIn('ps-gi-only', ids)
        rows = {r['id']: r for r in res.json().get('results') or []}
        best = rows['ps-shared-hub'].get('bestOffer') or rows['ps-shared-hub'].get(
            'best_offer'
        )
        self.assertEqual(_offer_store_id(best), 'hajigame')
        self.assertEqual(best.get('price'), 100_000)
