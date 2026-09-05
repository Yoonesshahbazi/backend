"""Admin games list includes in-stock capacities."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class GameAdminStockListTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(
            username='stock_admin',
            password='PassSecure99!',
            is_staff=True,
        )
        token = Token.objects.create(user=self.staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        for cap in (1, 2, 3):
            Capacity.objects.get_or_create(
                id=cap,
                defaults={
                    'label': f'ظرفیت {cap}',
                    'short': str(cap),
                    'description': str(cap),
                    'sort_order': cap,
                },
            )
        self.store = Store.objects.create(
            id='stock-store',
            name='Stock Store',
            name_fa='فروشگاه موجودی',
            is_active=True,
        )
        self.in_stock = Game.objects.create(
            id='ps-stock-game',
            title='Stock Game',
            title_fa='بازی موجود',
            console='playstation',
            legal_account=True,
        )
        self.oos = Game.objects.create(
            id='ps-oos-game',
            title='OOS Game',
            title_fa='بازی ناموجود',
            console='playstation',
            legal_account=True,
        )
        sg = StoreGame.objects.create(
            store=self.store, game=self.in_stock, is_active=True
        )
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=self.in_stock,
            capacity_id=1,
            price=100000,
            in_stock=False,
        )
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=self.in_stock,
            capacity_id=2,
            price=120000,
            in_stock=True,
        )
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=self.in_stock,
            capacity_id=3,
            price=140000,
            in_stock=True,
        )

    def test_list_includes_in_stock_capacities(self):
        res = self.client.get('/api/v1/manage/games/')
        self.assertEqual(res.status_code, 200)
        rows = {row['id']: row for row in res.json().get('results') or []}
        stock = rows['ps-stock-game']
        self.assertTrue(stock.get('inStock'))
        self.assertEqual(stock.get('inStockCapacities'), [2, 3])
        oos = rows['ps-oos-game']
        self.assertFalse(oos.get('inStock'))
        self.assertEqual(oos.get('inStockCapacities') or [], [])
