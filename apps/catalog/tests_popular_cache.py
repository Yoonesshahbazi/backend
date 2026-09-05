"""Popular shuffle uses a short-lived in-stock id cache."""
from django.core.cache import cache
from django.test import TestCase

from apps.catalog.models import Game
from apps.catalog.ordering import popular_hourly_shuffled
from apps.marketplace.models import Capacity, Offer, Store, StoreGame


class PopularInStockIdCacheTests(TestCase):
    def setUp(self):
        cache.clear()
        self.store = Store.objects.create(
            id='s1',
            name='Test',
            name_fa='تست',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
        )
        self.cap = Capacity.objects.create(
            id=1,
            label='1',
            short='۱',
            description='offline',
            sort_order=1,
        )
        self.g1 = Game.objects.create(id='g1', title='A', title_fa='آ', console='ps5')
        self.g2 = Game.objects.create(id='g2', title='B', title_fa='ب', console='ps5')
        for game in (self.g1, self.g2):
            sg = StoreGame.objects.create(store=self.store, game=game, is_active=True)
            Offer.objects.create(
                store_game=sg,
                capacity=self.cap,
                price=100 if game.id == 'g1' else 200,
                in_stock=True,
            )

    def test_second_call_reuses_cached_id_pool(self):
        first = list(
            popular_hourly_shuffled(
                store_kind=Store.KIND_ONLINE, limit=15
            ).values_list('id', flat=True)
        )
        self.assertEqual(set(first), {'g1', 'g2'})
        # Drop offers — without id-cache the pool would empty; with cache, same hour pool stays.
        Offer.objects.all().delete()
        second = list(
            popular_hourly_shuffled(
                store_kind=Store.KIND_ONLINE, limit=15
            ).values_list('id', flat=True)
        )
        self.assertEqual(set(second), {'g1', 'g2'})

    def test_empty_in_stock_pool_is_not_cached(self):
        Offer.objects.all().update(in_stock=False)
        empty = list(
            popular_hourly_shuffled(
                store_kind=Store.KIND_ONLINE, limit=15
            ).values_list('id', flat=True)
        )
        self.assertEqual(empty, [])
        Offer.objects.all().update(in_stock=True)
        # Must re-query immediately — empty must not stick in cache for 120s.
        restored = list(
            popular_hourly_shuffled(
                store_kind=Store.KIND_ONLINE, limit=15
            ).values_list('id', flat=True)
        )
        self.assertEqual(set(restored), {'g1', 'g2'})
