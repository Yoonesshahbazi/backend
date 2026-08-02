from django.test import TestCase, override_settings
from rest_framework.test import APIClient


@override_settings(
    SECURE_SSL_REDIRECT=False,
    SECURE_HSTS_SECONDS=0,
)
class CatalogPublicAccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_game_list_allow_any(self):
        res = self.client.get('/api/v1/games/')
        self.assertEqual(res.status_code, 200)

    def test_banners_allow_any(self):
        res = self.client.get('/api/v1/banners/')
        self.assertEqual(res.status_code, 200)

    def _banner_by_id(self, banner_id):
        res = self.client.get('/api/v1/banners/')
        self.assertEqual(res.status_code, 200)
        rows = res.json()
        return rows, next((r for r in rows if r.get('id') == banner_id), None)

    def test_banners_lead_with_telegram_campaign(self):
        rows, row = self._banner_by_id('campaign-cm-channel')
        self.assertGreaterEqual(len(rows), 1)
        self.assertEqual(rows[0].get('id'), 'campaign-cm-channel')
        self.assertEqual(row.get('kind'), 'campaign')
        self.assertEqual(row.get('label'), 'تلگرام')
        self.assertEqual(
            row.get('linkUrl') or row.get('link_url'), 'https://t.me/coremega_game'
        )
        banner = row.get('banner') or ''
        self.assertTrue(banner.endswith('/banners/campaign-cm-channel.webp'))
        self.assertNotIn('telegram', banner.lower())

    def test_banners_keep_gta_campaign(self):
        _, row = self._banner_by_id('campaign-gta6')
        self.assertIsNotNone(row)
        self.assertEqual(row.get('kind'), 'campaign')
        self.assertEqual(row.get('label'), 'جی‌تی‌ای')
        self.assertEqual(
            row.get('linkUrl') or row.get('link_url'), '/blog/gheymat-account-gta-6'
        )
