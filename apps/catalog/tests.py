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

    def test_banners_lead_with_gta_campaign(self):
        res = self.client.get('/api/v1/banners/')
        self.assertEqual(res.status_code, 200)
        rows = res.json()
        self.assertGreaterEqual(len(rows), 1)
        first = rows[0]
        self.assertEqual(first.get('kind'), 'campaign')
        self.assertEqual(first.get('label'), 'جی‌تی‌ای')
        self.assertEqual(first.get('linkUrl') or first.get('link_url'), '/blog/gheymat-account-gta-6')
