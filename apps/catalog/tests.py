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
