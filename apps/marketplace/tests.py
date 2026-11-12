"""Unit tests for crawler matching / capacity / price / adapter resolution."""
from __future__ import annotations

from django.test import SimpleTestCase, TestCase

from apps.marketplace.scraper.capacity import parse_capacity, parse_capacity_from_title
from apps.marketplace.scraper.constants import MAX_PRICE, MIN_PRICE
from apps.marketplace.scraper.matching import (
    build_queries,
    is_legal_account_title,
    score_product,
)
from apps.marketplace.scraper.stores import STORE_CONFIG
from apps.marketplace.scraper.runner import clean_offers
from apps.marketplace.scraper.store_config import resolve_store_adapter
from apps.marketplace.models import Store


class MatchingTests(SimpleTestCase):
    def test_legal_account_title(self):
        self.assertTrue(is_legal_account_title('خرید اکانت قانونی EA FC 25'))
        self.assertTrue(
            is_legal_account_title('اکانت بازی The Blood of Dawnwalker برای PS5')
        )
        self.assertFalse(is_legal_account_title('اکانت ظرفیتی The Blood of Dawnwalker'))
        self.assertFalse(is_legal_account_title('دیسک بازی FC 25'))
        self.assertFalse(
            is_legal_account_title(
                'اکانت قانونی بازی GTA VI برای PS5 | تمام رازها و حقایق کشف شده از بازی GTA 6 تا امروز'
            )
        )

    def test_gta6_legal_account_not_confused_with_gta_v(self):
        class Game:
            id = 'ps-gta6'
            title = 'Grand Theft Auto VI'
            console = 'playstation'

        right = {
            'title': {'rendered': 'خرید اکانت قانونی GTA 6 برای ps5'},
            'link': 'https://yungcenter.com/product/gta-6-ps5/',
        }
        wrong = {
            'title': {'rendered': 'اکانت قانونی grand theft auto gta v ps4&ps5'},
            'link': 'https://yungcenter.com/product/gta-v/',
        }
        good = score_product(right, Game())
        bad = score_product(wrong, Game())
        self.assertTrue(good.get('legal'))
        self.assertFalse(good.get('reject_reason'))
        self.assertGreaterEqual(good.get('coverage') or 0, 0.65)
        self.assertGreaterEqual(good.get('score') or 0, 16)
        self.assertTrue(bad.get('reject_reason'))
        queries = build_queries(Game())
        self.assertTrue(any(q.startswith('GTA 6') for q in queries))

    def test_dawnwalker_aliases_in_search_queries(self):
        class Game:
            id = 'ps-the-blood-of-dawnwalker'
            title = 'The Blood of Dawnwalker'
            console = 'playstation'

        queries = build_queries(Game())
        self.assertTrue(any('Dawnwalker' in q for q in queries))
        self.assertTrue(any(q.endswith('اکانت قانونی') for q in queries))

    def test_yungcenter_store_api_enabled(self):
        cfg = STORE_CONFIG['yungcenter']
        self.assertTrue(cfg.get('store_api'))
        self.assertIn('wc/store', cfg['store_api'])

    def test_gameplayiran_store_api_enabled(self):
        cfg = STORE_CONFIG['gameplayiran']
        self.assertEqual(cfg['origin'], 'https://game-play-iran.com')
        self.assertIn('wc/store', cfg['store_api'])

    def test_score_product_prefers_legal_match(self):
        class Game:
            id = 'ps-fc-25'
            title = 'EA Sports FC 25'
            console = 'playstation'

        product = {
            'title': {'rendered': 'اکانت قانونی EA Sports FC 25 ظرفیت 3'},
            'link': 'https://example.com/p/1',
        }
        meta = score_product(product, Game())
        self.assertTrue(meta.get('legal'))
        self.assertGreaterEqual(meta.get('score') or 0, 16)
        self.assertGreaterEqual(meta.get('coverage') or 0, 0.6)
        self.assertFalse(meta.get('reject_reason'))

    def test_black_ops_versions_not_confused(self):
        class Game:
            id = 'ps-cod-bo2'
            title = 'Call of Duty Black Ops 2'
            console = 'playstation'

        wrong = {
            'title': {'rendered': 'اکانت قانونی Call of Duty Black Ops 3 ظرفیت 2'},
            'link': 'https://example.com/bo3',
        }
        right = {
            'title': {'rendered': 'اکانت قانونی Call of Duty Black Ops 2 ظرفیت 2'},
            'link': 'https://example.com/bo2',
        }
        bad = score_product(wrong, Game())
        good = score_product(right, Game())
        self.assertTrue(bad.get('reject_reason'))
        self.assertLess(bad.get('score') or 0, 0)
        self.assertFalse(good.get('reject_reason'))
        self.assertGreaterEqual(good.get('score') or 0, 16)

    def test_fc_year_not_confused(self):
        class Game:
            id = 'ps-ea-fc-27'
            title = 'EA Sports FC 27'
            console = 'playstation'

        wrong = {
            'title': {'rendered': 'اکانت قانونی EA Sports FC 25'},
            'link': 'https://example.com/fc25',
        }
        meta = score_product(wrong, Game())
        self.assertTrue(meta.get('reject_reason') or (meta.get('score') or 0) < 0)


class CapacityTests(SimpleTestCase):
    def test_parse_capacity_levels(self):
        self.assertEqual(parse_capacity('ظرفیت 1'), 1)
        self.assertEqual(parse_capacity('ظرفیت دوم'), 2)
        self.assertEqual(parse_capacity('اشتراکی'), 3)
        self.assertIsNone(parse_capacity('اجاره ظرفیت 3'))

    def test_parse_capacity_from_title(self):
        self.assertEqual(parse_capacity_from_title('اکانت قانونی فول'), 1)
        self.assertEqual(parse_capacity_from_title('اکانت قانونی اشتراکی'), 3)
        self.assertEqual(parse_capacity_from_title('ظرفیت 2 آنلاین'), 2)
        self.assertEqual(
            parse_capacity_from_title('بازی فیفا اکانت قانونی ظرفيت دو'),
            2,
        )
        self.assertEqual(parse_capacity_from_title('ظرفيت سه'), 3)
        self.assertEqual(parse_capacity('ظرفيت اول'), 1)


class PriceCleanTests(SimpleTestCase):
    def test_clean_offers_band_and_cheapest(self):
        rows = [
            {
                'store_id': 'a',
                'capacity': 3,
                'price': MIN_PRICE - 1,
                'product_title': 'اکانت قانونی Test Game',
            },
            {
                'store_id': 'a',
                'capacity': 3,
                'price': 900_000,
                'product_title': 'اکانت قانونی Test Game',
            },
            {
                'store_id': 'a',
                'capacity': 3,
                'price': 800_000,
                'product_title': 'اکانت قانونی Test Game',
            },
            {
                'store_id': 'a',
                'capacity': 3,
                'price': MAX_PRICE + 1,
                'product_title': 'اکانت قانونی Test Game',
            },
            {
                'store_id': 'a',
                'capacity': 3,
                'price': 850_000,
                'product_title': 'کنسول پلی استیشن',
            },
        ]
        cleaned = clean_offers(rows)
        self.assertEqual(len(cleaned), 1)
        self.assertEqual(cleaned[0]['price'], 800_000)


class StoreAdapterTests(TestCase):
    def test_resolve_from_db_urls(self):
        store = Store(
            id='newshop',
            name='New Shop',
            name_fa='فروشگاه جدید',
            url='https://newshop.example.com',
            store_kind=Store.KIND_ONLINE,
            crawler_enabled=True,
            crawler_key='newshop',
            origin_url='https://newshop.example.com',
            api_base_url='https://newshop.example.com/wp-json/wp/v2/product',
            store_api_url='https://newshop.example.com/wp-json/wc/store/v1/products',
        )
        cfg = resolve_store_adapter(store)
        self.assertIsNotNone(cfg)
        self.assertIn('wp/v2/product', cfg['api'])
        self.assertIn('wc/store', cfg['store_api'])

    def test_synthesize_from_origin_when_api_empty(self):
        store = Store(
            id='synthshop',
            name='Synth',
            name_fa='سینث',
            url='https://synth.example.com',
            store_kind=Store.KIND_ONLINE,
            crawler_enabled=True,
            origin_url='https://synth.example.com',
        )
        cfg = resolve_store_adapter(store)
        self.assertIsNotNone(cfg)
        self.assertEqual(cfg['origin'], 'https://synth.example.com')
        self.assertTrue(cfg['api'].endswith('/wp-json/wp/v2/product'))

    def test_builtin_fallback(self):
        store = Store(
            id='halagame',
            name='Hala',
            name_fa='حالا',
            store_kind=Store.KIND_ONLINE,
            crawler_enabled=True,
            crawler_key='halagame',
        )
        cfg = resolve_store_adapter(store)
        self.assertIsNotNone(cfg)
        self.assertIn('halagame.ir', cfg['origin'])

    def test_physical_save_disables_crawler(self):
        store = Store.objects.create(
            id='phys1',
            name='Phys',
            name_fa='حضوری',
            store_kind=Store.KIND_PHYSICAL,
            crawler_enabled=True,
        )
        store.refresh_from_db()
        self.assertFalse(store.crawler_enabled)

    def test_physical_never_gets_adapter_or_crawl_queue(self):
        from apps.marketplace.scraper.store_config import (
            filter_online_store_ids,
            get_store_config,
            load_store_configs,
            resolve_store_adapter,
        )
        from apps.marketplace.services_sync import crawlable_stores_qs

        store = Store.objects.create(
            id='phys-crawl-block',
            name='Phys Block',
            name_fa='حضوری بلاک',
            store_kind=Store.KIND_PHYSICAL,
            is_active=True,
            crawler_enabled=True,
            url='https://t.me/example',
        )
        self.assertIsNone(resolve_store_adapter(store))
        self.assertIsNone(get_store_config(store.id))
        self.assertEqual(load_store_configs([store.id]), {})
        self.assertEqual(filter_online_store_ids([store.id, 'halagame']), ['halagame'])
        self.assertFalse(crawlable_stores_qs().filter(id=store.id).exists())
        with self.assertRaises(ValueError):
            crawlable_stores_qs(store.id)

    def test_cron_skips_store_with_manual_crawl_job(self):
        from apps.marketplace.models import SyncJob
        from apps.marketplace.services_sync import (
            KIND_OFFERS_STORE,
            next_store_for_cron,
        )

        a = Store.objects.create(
            id='iso-a',
            name='A',
            name_fa='الف',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            crawler_enabled=True,
            url='https://a.example.com',
            origin_url='https://a.example.com',
        )
        b = Store.objects.create(
            id='iso-b',
            name='B',
            name_fa='ب',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            crawler_enabled=True,
            url='https://b.example.com',
            origin_url='https://b.example.com',
        )
        SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={'store_id': a.id, 'isolated_store': True},
        )
        picked = next_store_for_cron()
        self.assertIsNotNone(picked)
        self.assertEqual(picked.id, b.id)
        self.assertNotEqual(picked.id, a.id)


class ThrottleAndProgressTests(SimpleTestCase):
    def test_adaptive_throttle_shrinks_and_grows(self):
        from apps.marketplace.scraper.throttle import AdaptiveThrottle

        t = AdaptiveThrottle(start_ms=200, min_ms=80, max_ms=2000)
        for _ in range(6):
            t.after_ok()
        self.assertLess(t.delay_ms, 200)
        t.after_error(429)
        self.assertGreater(t.delay_ms, 80)

    def test_progress_throttler_batches(self):
        from apps.marketplace.scraper.progress_io import ProgressThrottler

        seen = []
        th = ProgressThrottler(
            lambda p: seen.append(p), min_seconds=999, min_pct_delta=10
        )
        th({'progress_pct': 1, 'status': 'running'})
        th({'progress_pct': 2, 'status': 'running'})
        th({'progress_pct': 15, 'status': 'running'})
        th({'progress_pct': 100, 'status': 'completed'})
        self.assertEqual(len(seen), 3)  # first, +10pct, completed
        self.assertEqual(seen[-1]['status'], 'completed')

    def test_queue_progress_estimate(self):
        from apps.marketplace.services_sync import estimate_sync_progress

        mid = estimate_sync_progress(
            phase='queue',
            done_stores=1,
            total_stores=4,
            done_games=50,
            total_games=100,
            has_discover=False,
        )
        # 1 store done + half of current → ~37.5%
        self.assertGreater(mid['progress_pct'], 30)
        self.assertLess(mid['progress_pct'], 45)
