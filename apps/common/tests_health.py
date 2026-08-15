from django.test import SimpleTestCase, override_settings


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class HealthViewTests(SimpleTestCase):
    def test_api_health_is_public(self):
        res = self.client.get('/api/v1/health/')
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('ok'))

    def test_root_health_is_public(self):
        res = self.client.get('/health/')
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('ok'))
