"""DAU/WAU/MAU from real store entries, not page views."""
from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone

from apps.common.site_analytics import build_store_engagement
from apps.marketplace.models import OutboundClick, Store


class StoreEngagementTests(TestCase):
    def setUp(self):
        self.store = Store.objects.create(
            id='eng-store',
            name='Eng',
            name_fa='انگیج',
            is_active=True,
        )
        self.today = timezone.localdate()

    def at(self, days_ago):
        local = datetime.combine(self.today - timedelta(days=days_ago), time(12, 0))
        return timezone.make_aware(local, timezone.get_current_timezone())

    def click(self, key, *, days_ago=0, status=OutboundClick.STATUS_LANDED, internal=False):
        return OutboundClick.objects.create(
            store=self.store,
            visitor_key=key,
            status=status,
            is_internal=internal,
            landed_at=None if status == OutboundClick.STATUS_PENDING else self.at(days_ago),
            url='https://shop.example/item',
        )

    def test_pending_blank_and_internal_do_not_count(self):
        self.click('visitor-pending1', status=OutboundClick.STATUS_PENDING)
        self.click('')
        self.click('visitor-internal', internal=True)
        data = build_store_engagement()
        self.assertEqual(data['dau'], 0)
        self.assertEqual(data['wau'], 0)
        self.assertEqual(data['mau'], 0)
        self.assertEqual(data['clicks_30d'], 0)
        self.assertIsNone(data['average_activity'])
        self.assertEqual(len(data['series']), 30)

    def test_same_visitor_counts_once_and_clicks_set_the_average(self):
        self.click('visitor-aaaa-1')
        self.click('visitor-aaaa-1')
        self.click('visitor-bbbb-2')
        data = build_store_engagement()
        self.assertEqual(data['dau'], 2)
        self.assertEqual(data['wau'], 2)
        self.assertEqual(data['mau'], 2)
        self.assertEqual(data['clicks_30d'], 3)
        self.assertEqual(data['average_activity'], 1.5)
        self.assertEqual(data['series'][-1]['date'], self.today.isoformat())
        self.assertEqual(data['series'][-1]['dau'], 2)

    def test_windows_count_people_not_the_sum_of_days(self):
        self.click('visitor-today01')
        self.click('visitor-today01', days_ago=6)
        self.click('visitor-weekout1', days_ago=7)
        self.click('visitor-monthin1', days_ago=29)
        self.click('visitor-monthout', days_ago=30)
        data = build_store_engagement()
        self.assertEqual(data['dau'], 1)
        self.assertEqual(data['wau'], 1)
        self.assertEqual(data['mau'], 3)
        self.assertEqual(data['clicks_30d'], 4)
        self.assertEqual(data['average_activity'], 1.3)

    def test_converted_click_counts_on_conversion_day(self):
        OutboundClick.objects.create(
            store=self.store,
            visitor_key='visitor-conv-01',
            status=OutboundClick.STATUS_CONVERTED,
            converted_at=self.at(0),
            url='https://shop.example/item',
        )
        self.assertEqual(build_store_engagement()['dau'], 1)
