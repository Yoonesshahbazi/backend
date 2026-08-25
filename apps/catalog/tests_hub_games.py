"""Launch hubs stay in the online catalog before that channel has offers."""
from __future__ import annotations

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.hubs import is_gta6_search_query
from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class HubCatalogApiTests(TestCase):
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
        self.gta = Game.objects.create(
            id='ps-gta6',
            title='Grand Theft Auto VI',
            title_fa='جی‌تی‌ای ۶',
            console='playstation',
            platforms=['ps5'],
            featured=True,
            trending=True,
        )
        self.gta_v = Game.objects.create(
            id='ps-grand-theft-auto-v',
            title='Grand Theft Auto V',
            title_fa='جی‌تی‌ای ۵',
            console='playstation',
            platforms=['ps5'],
        )
        self.noise = Game.objects.create(
            id='ps-halo-noise',
            title='Something Else',
            title_fa='چیز دیگر',
            console='playstation',
            platforms=['ps5'],
        )
        online = Store.objects.create(
            id='hub-online',
            name='Online',
            name_fa='آنلاین',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com',
        )
        physical = Store.objects.create(
            id='hub-physical',
            name='Physical',
            name_fa='حضوری',
            store_kind=Store.KIND_PHYSICAL,
            is_active=True,
            url='https://t.me/example',
        )
        sg_v = StoreGame.objects.create(store=online, game=self.gta_v, is_active=True)
        Offer.objects.create(
            store_game=sg_v,
            store=online,
            game=self.gta_v,
            capacity_id=2,
            price=600_000,
            in_stock=True,
        )
        sg_phys = StoreGame.objects.create(
            store=physical, game=self.gta, is_active=True
        )
        Offer.objects.create(
            store_game=sg_phys,
            store=physical,
            game=self.gta,
            capacity_id=2,
            price=3_499_000,
            in_stock=True,
        )
        sg_noise = StoreGame.objects.create(
            store=physical, game=self.noise, is_active=True
        )
        Offer.objects.create(
            store_game=sg_noise,
            store=physical,
            game=self.noise,
            capacity_id=2,
            price=100_000,
            in_stock=True,
        )

    def test_gta6_query_detector(self):
        self.assertTrue(is_gta6_search_query('gta 6'))
        self.assertTrue(is_gta6_search_query('GTA VI'))
        self.assertTrue(is_gta6_search_query('جی تی ای ۶'))
        self.assertFalse(is_gta6_search_query('gta'))
        self.assertFalse(is_gta6_search_query('gta 5'))

    def test_online_list_includes_gta6_without_online_offers(self):
        res = self.client.get('/api/v1/games/', {'store_kind': 'online'})
        self.assertEqual(res.status_code, 200)
        ids = [r['id'] for r in res.json().get('results', [])]
        self.assertIn('ps-gta6', ids)
        self.assertIn('ps-grand-theft-auto-v', ids)
        self.assertNotIn('ps-halo-noise', ids)

    def test_online_search_ranks_gta6_above_gta_v(self):
        res = self.client.get(
            '/api/v1/games/search/',
            {'q': 'gta 6', 'store_kind': 'online'},
        )
        self.assertEqual(res.status_code, 200)
        ids = [r['id'] for r in res.json().get('results', [])]
        self.assertEqual(ids, ['ps-gta6'])
        self.assertNotIn('ps-grand-theft-auto-v', ids)

    def test_featured_and_trending_pin_gta6(self):
        feat = self.client.get('/api/v1/games/featured/', {'store_kind': 'online'})
        self.assertEqual(feat.status_code, 200)
        feat_ids = [r['id'] for r in feat.json()]
        self.assertEqual(feat_ids[0], 'ps-gta6')

        trend = self.client.get('/api/v1/games/trending/', {'store_kind': 'online'})
        self.assertEqual(trend.status_code, 200)
        trend_ids = [r['id'] for r in trend.json()]
        self.assertEqual(trend_ids[0], 'ps-gta6')
