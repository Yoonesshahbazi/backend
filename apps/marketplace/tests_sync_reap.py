from datetime import timedelta

from django.test import TestCase, override_settings
from django.utils import timezone

from apps.marketplace.models import SyncJob
from apps.marketplace.services_sync import reap_stale_offer_jobs


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class ReapStaleOfferJobsTests(TestCase):
    def test_reaps_offer_jobs_stuck_past_threshold(self):
        stuck = SyncJob.objects.create(
            kind='offers',
            status=SyncJob.STATUS_RUNNING,
            started_at=timezone.now() - timedelta(hours=3),
            params={'source': 'cron'},
        )
        SyncJob.objects.filter(pk=stuck.pk).update(
            updated_at=timezone.now() - timedelta(hours=2)
        )
        fresh = SyncJob.objects.create(
            kind='offers',
            status=SyncJob.STATUS_RUNNING,
            started_at=timezone.now(),
            params={'source': 'cron'},
        )

        n = reap_stale_offer_jobs(stale_minutes=25)
        self.assertEqual(n, 1)

        stuck.refresh_from_db()
        fresh.refresh_from_db()
        self.assertEqual(stuck.status, SyncJob.STATUS_FAILED)
        self.assertIsNotNone(stuck.finished_at)
        self.assertIn('بدون پیشرفت', stuck.error)
        self.assertEqual(fresh.status, SyncJob.STATUS_RUNNING)

    def test_ignores_non_offer_jobs(self):
        other = SyncJob.objects.create(
            kind='blog',
            status=SyncJob.STATUS_RUNNING,
            started_at=timezone.now() - timedelta(hours=3),
        )
        SyncJob.objects.filter(pk=other.pk).update(
            updated_at=timezone.now() - timedelta(hours=2)
        )
        self.assertEqual(reap_stale_offer_jobs(stale_minutes=25), 0)
        other.refresh_from_db()
        self.assertEqual(other.status, SyncJob.STATUS_RUNNING)
