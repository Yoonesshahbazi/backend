from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.marketplace.models import OutboundClick, Store


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class PostbackSecretTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.store = Store.objects.create(
            id='test-store-pb',
            name='Test Store',
            name_fa='تست',
            url='https://example.com',
            postback_secret='super-secret-value-32chars-long!!',
            is_active=True,
        )
        self.click = OutboundClick.objects.create(
            store=self.store,
            url='https://example.com/product',
            status=OutboundClick.STATUS_PENDING,
        )

    def test_rejects_missing_secret_config(self):
        self.store.postback_secret = ''
        self.store.save(update_fields=['postback_secret'])
        res = self.client.post(
            '/api/v1/clicks/conversion/',
            {'token': str(self.click.token), 'secret': 'anything'},
            format='json',
        )
        self.assertEqual(res.status_code, 403)
        self.assertEqual(res.json().get('code'), 'postback_secret_required')

    def test_rejects_wrong_secret(self):
        res = self.client.post(
            '/api/v1/clicks/conversion/',
            {'token': str(self.click.token), 'secret': 'wrong'},
            format='json',
        )
        self.assertEqual(res.status_code, 403)

    def test_accepts_valid_secret(self):
        res = self.client.post(
            '/api/v1/clicks/conversion/',
            {
                'token': str(self.click.token),
                'secret': 'super-secret-value-32chars-long!!',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('ok'))
