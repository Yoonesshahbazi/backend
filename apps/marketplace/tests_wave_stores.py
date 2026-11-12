"""Wave-1 online shops: crawl list, manual crawl, referral signup reuse."""
from __future__ import annotations

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.marketplace.models import PartnershipRequest, Store
from apps.marketplace.partnership_views import match_store_for_partnership
from apps.marketplace.scraper.store_config import get_store_config
from apps.marketplace.services_sync import crawlable_stores_qs

User = get_user_model()

WAVE = (
    {
        'id': 'ruppellgame',
        'name': 'Ruppel Game',
        'name_fa': 'روپل گیم',
        'url': 'https://ruppellgame.com/',
        'origin_url': 'https://ruppellgame.com',
        'api_base_url': 'https://ruppellgame.com/wp-json/wp/v2/product',
        'store_api_url': 'https://ruppellgame.com/wp-json/wc/store/v1/products',
    },
    {
        'id': 'gameon1',
        'name': 'Game On',
        'name_fa': 'گیم‌آن',
        'url': 'https://gameon1.ir/',
        'origin_url': 'https://gameon1.ir',
        'api_base_url': 'https://gameon1.ir/wp-json/wp/v2/product',
        'store_api_url': 'https://gameon1.ir/wp-json/wc/store/v1/products',
    },
    {
        'id': 'gameor',
        'name': 'Gameor',
        'name_fa': 'گیمور',
        'url': 'https://gameor.ir/',
        'origin_url': 'https://gameor.ir',
        'api_base_url': 'https://gameor.ir/wp-json/wp/v2/product',
        'store_api_url': 'https://gameor.ir/wp-json/wc/store/v1/products',
    },
)


def _make_wave_store(row, **overrides):
    data = {
        'logo': f"/stores/{row['id']}.png",
        'crawler_key': row['id'],
        'crawler_enabled': True,
        'store_kind': Store.KIND_ONLINE,
        'is_active': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'affiliate_enabled': False,
        'contract_status': Store.CONTRACT_DRAFT,
    }
    data.update(row)
    data.update(overrides)
    return Store.objects.create(**data)


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class WaveStoreCrawlListTests(TestCase):
    def setUp(self):
        self.stores = [_make_wave_store(row) for row in WAVE]

    def test_three_shops_are_on_the_inventory_sync_list(self):
        ids = set(crawlable_stores_qs().values_list('id', flat=True))
        self.assertTrue({'ruppellgame', 'gameon1', 'gameor'} <= ids)

    def test_manual_crawl_still_finds_a_shop_when_cron_flag_is_off(self):
        store = Store.objects.get(id='gameor')
        store.crawler_enabled = False
        store.save(update_fields=['crawler_enabled'])
        self.assertNotIn('gameor', set(crawlable_stores_qs().values_list('id', flat=True)))
        found = list(crawlable_stores_qs('gameor').values_list('id', flat=True))
        self.assertEqual(found, ['gameor'])

    def test_adapter_uses_builtin_config_when_db_urls_are_empty(self):
        store = Store.objects.get(id='ruppellgame')
        store.api_base_url = ''
        store.store_api_url = ''
        store.origin_url = ''
        store.save(update_fields=['api_base_url', 'store_api_url', 'origin_url'])
        cfg = get_store_config('ruppellgame')
        self.assertEqual(
            cfg['store_api'],
            'https://ruppellgame.com/wp-json/wc/store/v1/products',
        )
        self.assertEqual(cfg['api'], 'https://ruppellgame.com/wp-json/wp/v2/product')


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class WaveStoreManualCrawlApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        staff = User.objects.create_user(
            username='wave_admin',
            password='PassSecure99!',
            is_staff=True,
        )
        token = Token.objects.create(user=staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        _make_wave_store(WAVE[0])

    def test_admin_can_start_a_single_store_crawl(self):
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 1, 'offer_count': 1},
        ) as mock_sync:
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'ruppellgame', 'skipFreshHours': 0, 'async': False},
                format='json',
            )
        self.assertEqual(res.status_code, 200, res.content)
        mock_sync.assert_called_once()
        self.assertEqual(mock_sync.call_args.kwargs['store_id'], 'ruppellgame')
        self.assertEqual(mock_sync.call_args.kwargs['skip_fresh_hours'], 0)

    def test_manual_crawl_works_when_shop_is_off_the_cron_list(self):
        store = Store.objects.get(id='ruppellgame')
        store.crawler_enabled = False
        store.save(update_fields=['crawler_enabled'])
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 0, 'offer_count': 0},
        ) as mock_sync:
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'ruppellgame', 'async': False},
                format='json',
            )
        self.assertEqual(res.status_code, 200, res.content)
        self.assertEqual(mock_sync.call_args.kwargs['store_id'], 'ruppellgame')


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class WaveStoreReferralActivateTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        staff = User.objects.create_user(
            username='wave_partner_admin',
            password='PassSecure99!',
            is_staff=True,
        )
        token = Token.objects.create(user=staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        self.store = _make_wave_store(WAVE[0])

    def test_persian_signup_reuses_the_crawler_store(self):
        self.assertEqual(
            match_store_for_partnership('روپل گیم', 'https://www.ruppellgame.com/shop').id,
            'ruppellgame',
        )
        public = APIClient()
        created = public.post(
            '/api/v1/partnerships/',
            {
                'kind': 'online',
                'representativeName': 'Ali',
                'phone': '09121234567',
                'storeName': 'روپل گیم',
                'website': 'https://www.ruppellgame.com/',
                'deliveryDays': 1,
                'termsAccepted': True,
                'consoles': ['ps5'],
            },
            format='json',
        )
        self.assertEqual(created.status_code, 201, created.content)
        res = self.client.post(
            f"/api/v1/manage/partnerships/{created.json()['id']}/activate/",
            {},
            format='json',
        )
        self.assertEqual(res.status_code, 200, res.content)
        self.assertEqual(Store.objects.filter(id__startswith='ruppellgame').count(), 1)
        req = PartnershipRequest.objects.get(pk=created.json()['id'])
        store = req.created_store
        self.assertEqual(store.id, 'ruppellgame')
        self.assertTrue(store.crawler_enabled)
        self.assertEqual(
            store.api_base_url,
            'https://ruppellgame.com/wp-json/wp/v2/product',
        )
        self.assertEqual(store.referral_param, 'ref')
        self.assertEqual(store.referral_code, 'coremega')
        self.assertFalse(store.affiliate_is_live())

    def test_live_contract_appends_the_same_referral_code(self):
        self.store.affiliate_enabled = True
        self.store.contract_status = Store.CONTRACT_ACTIVE
        self.store.save(update_fields=['affiliate_enabled', 'contract_status'])
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'ruppellgame',
                'url': 'https://ruppellgame.com/product/stellar-blade/',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        dest = res.json().get('destinationUrl') or ''
        self.assertIn('ref=coremega', dest)

    def test_draft_contract_does_not_append_referral(self):
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'ruppellgame',
                'url': 'https://ruppellgame.com/product/stellar-blade/',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        dest = res.json().get('destinationUrl') or ''
        self.assertNotIn('ref=', dest)
