"""Single-store admin crawl is isolated from the global offers queue."""
from __future__ import annotations

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.marketplace.models import Store, SyncJob
from apps.marketplace.services_sync import KIND_OFFERS, KIND_OFFERS_STORE

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class IsolatedStoreCrawlTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        staff = User.objects.create_user(
            username='admin_iso',
            password='pass-secure-1',
            is_staff=True,
        )
        self.client.credentials(
            HTTP_AUTHORIZATION=f'Token {Token.objects.create(user=staff).key}'
        )
        self.sheyde = Store.objects.create(
            id='sheydegame',
            name='Sheyde',
            name_fa='شیده گیم',
            url='https://www.sheydegame.com/',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            crawler_enabled=True,
            origin_url='https://www.sheydegame.com',
            store_api_url='https://www.sheydegame.com/wp-json/wc/store/v1/products',
        )
        self.gpi = Store.objects.create(
            id='gameplayiran',
            name='GPI',
            name_fa='گیم پلی ایران',
            url='https://game-play-iran.com/',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            crawler_enabled=True,
            origin_url='https://game-play-iran.com',
            store_api_url='https://game-play-iran.com/wp-json/wc/store/v1/products',
        )

    def test_single_store_starts_while_global_queue_running(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS,
            status=SyncJob.STATUS_RUNNING,
            params={'use_queue': True, 'source': 'cron'},
        )
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 2, 'offer_count': 2},
        ) as mock_sync:
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'sheydegame', 'async': False},
                format='json',
            )
        self.assertEqual(res.status_code, 200)
        mock_sync.assert_called_once()
        kwargs = mock_sync.call_args.kwargs
        self.assertEqual(kwargs['store_id'], 'sheydegame')
        self.assertEqual(kwargs['skip_fresh_hours'], 0)
        self.assertFalse(kwargs.get('discover'))

    def test_global_queue_still_blocked_by_running_offers_job(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS,
            status=SyncJob.STATUS_RUNNING,
            params={'use_queue': True},
        )
        res = self.client.post(
            '/api/v1/manage/sync/offers/',
            {'async': False},
            format='json',
        )
        self.assertEqual(res.status_code, 409)

    def test_cron_tick_on_same_store_does_not_block_manual(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS,
            status=SyncJob.STATUS_RUNNING,
            params={
                'mode': 'store_rotate',
                'source': 'cron',
                'store_id': 'sheydegame',
            },
        )
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 1, 'offer_count': 1},
        ) as mock_sync:
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'store_id': 'sheydegame', 'async': False},
                format='json',
            )
        self.assertEqual(res.status_code, 200)
        mock_sync.assert_called_once()
        self.assertEqual(mock_sync.call_args.kwargs['store_id'], 'sheydegame')

    def test_same_store_manual_job_conflicts(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={'store_id': 'sheydegame', 'isolated_store': True},
        )
        res = self.client.post(
            '/api/v1/manage/sync/offers/',
            {'storeId': 'sheydegame', 'async': False},
            format='json',
        )
        self.assertEqual(res.status_code, 409)
        self.assertIn('همین فروشگاه', res.json().get('detail') or '')

    def test_other_store_manual_allowed_while_one_store_runs(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={'store_id': 'sheydegame', 'isolated_store': True},
        )
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 1},
        ) as mock_sync:
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'gameplayiran', 'async': False},
                format='json',
            )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(mock_sync.call_args.kwargs['store_id'], 'gameplayiran')

    def test_async_job_kind_is_offers_store(self):
        with patch('threading.Thread') as mock_thread:
            mock_thread.return_value.start = lambda: None
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'sheydegame', 'skipFreshHours': 3},
                format='json',
            )
        self.assertEqual(res.status_code, 202)
        body = res.json()
        self.assertTrue(body.get('isolatedStore'))
        job = SyncJob.objects.get(pk=body['jobId'])
        self.assertEqual(job.kind, KIND_OFFERS_STORE)
        self.assertEqual((job.params or {}).get('store_id'), 'sheydegame')
        self.assertEqual((job.params or {}).get('skip_fresh_hours'), 0)
        self.assertIn('شیده گیم', body.get('detail') or '')

    def test_get_lists_active_isolated_jobs(self):
        SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={
                'store_id': 'sheydegame',
                'isolated_store': True,
                'progress': {'progress_pct': 41, 'eta_seconds': 120},
            },
            done_games=4,
            total_games=10,
        )
        res = self.client.get('/api/v1/manage/sync/offers/')
        self.assertEqual(res.status_code, 200)
        body = res.json()
        active = body.get('activeJobs') or []
        self.assertEqual(len(active), 1)
        self.assertEqual(active[0].get('storeId'), 'sheydegame')
        self.assertTrue(active[0].get('isolatedStore'))
        self.assertEqual(active[0].get('kind'), KIND_OFFERS_STORE)

    def test_force_isolated_stops_global_and_other_store_jobs(self):
        global_job = SyncJob.objects.create(
            kind=KIND_OFFERS,
            status=SyncJob.STATUS_RUNNING,
            params={'mode': 'store_rotate', 'source': 'cron', 'store_id': 'nakhlmarket'},
        )
        other = SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={'store_id': 'gameplayiran', 'isolated_store': True},
        )
        with patch(
            'apps.dashboard.views.run_sync_store_offers',
            return_value={'upserted': 1},
        ):
            res = self.client.post(
                '/api/v1/manage/sync/offers/',
                {'storeId': 'sheydegame', 'async': False, 'force': True},
                format='json',
            )
        self.assertEqual(res.status_code, 200)
        global_job.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(global_job.status, SyncJob.STATUS_FAILED)
        self.assertEqual(other.status, SyncJob.STATUS_FAILED)

    def test_cancel_stops_only_that_store_job(self):
        target = SyncJob.objects.create(
            kind=KIND_OFFERS_STORE,
            status=SyncJob.STATUS_RUNNING,
            params={'store_id': 'sheydegame', 'isolated_store': True},
        )
        other = SyncJob.objects.create(
            kind=KIND_OFFERS,
            status=SyncJob.STATUS_RUNNING,
            params={'mode': 'store_rotate', 'source': 'cron', 'store_id': 'gameplayiran'},
        )
        res = self.client.post(
            '/api/v1/manage/sync/offers/',
            {'cancel': True, 'jobId': target.id},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json().get('status'), 'cancelled')
        target.refresh_from_db()
        other.refresh_from_db()
        self.assertEqual(target.status, SyncJob.STATUS_FAILED)
        self.assertEqual(other.status, SyncJob.STATUS_RUNNING)
        self.assertIn('متوقف', target.error)
