"""Timed homepage campaign slides (no DB)."""
from datetime import datetime, timedelta, timezone

from django.test import SimpleTestCase

from apps.catalog.campaign_banners import (
    GTA6_GAMEPLAY_NEWS_UNTIL,
    live_home_campaign_banners,
)

IRAN = timezone(timedelta(hours=3, minutes=30))


class LiveHomeCampaignBannerTests(SimpleTestCase):
    def test_gameplay_news_leads_through_pin_window(self):
        now = datetime(2026, 8, 28, 23, 0, tzinfo=IRAN)
        ids = [row['id'] for row in live_home_campaign_banners(now=now)]
        self.assertEqual(ids[0], 'campaign-gta6-netflix')
        lead = live_home_campaign_banners(now=now)[0]
        self.assertTrue(lead['banner'].endswith('/banners/gta6-netflix-cover.webp'))
        self.assertEqual(lead['link_url'], '/blog/khabar-gta-6-gameplay-netflix')
        self.assertEqual(lead['title_fa'], 'نقد و بررسی جی‌تی‌ای ۶؛ گیم‌پلی رسمی GTA 6')
        self.assertIn('campaign-cm-channel', ids)
        self.assertIn('campaign-gta6', ids)
        hub = next(row for row in live_home_campaign_banners(now=now) if row['id'] == 'campaign-gta6')
        self.assertEqual(hub['link_url'], '/landing/gta6')
        self.assertEqual(GTA6_GAMEPLAY_NEWS_UNTIL, '2026-09-11T23:59:00+03:30')

    def test_gameplay_news_still_leads_after_friday(self):
        now = datetime(2026, 8, 29, 0, 0, tzinfo=IRAN)
        ids = [row['id'] for row in live_home_campaign_banners(now=now)]
        self.assertEqual(ids[0], 'campaign-gta6-netflix')
        self.assertEqual(
            live_home_campaign_banners(now=now)[0]['link_url'],
            '/blog/khabar-gta-6-gameplay-netflix',
        )

    def test_gameplay_news_drops_after_pin(self):
        now = datetime(2026, 9, 12, 0, 0, tzinfo=IRAN)
        ids = [row['id'] for row in live_home_campaign_banners(now=now)]
        self.assertNotIn('campaign-gta6-netflix', ids)
        self.assertEqual(ids[0], 'campaign-cm-channel')
