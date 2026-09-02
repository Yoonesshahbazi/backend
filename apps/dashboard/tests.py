from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

User = get_user_model()


@override_settings(
    SECURE_SSL_REDIRECT=False,
    SECURE_HSTS_SECONDS=0,
)
class ManagePermissionSecurityTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(
            username='staff_sec',
            password='pass-secure-1',
            is_staff=True,
        )
        self.staff_token = Token.objects.create(user=self.staff)
        self.user = User.objects.create_user(
            username='end_user_sec',
            password='pass-secure-1',
            is_staff=False,
        )
        Token.objects.create(user=self.user)

    def test_manage_stats_requires_auth(self):
        res = self.client.get('/api/v1/manage/stats/')
        self.assertIn(res.status_code, (401, 403))

    def test_manage_stats_staff_ok(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.staff_token.key}')
        res = self.client.get('/api/v1/manage/stats/')
        self.assertEqual(res.status_code, 200)

    def test_user_list_omits_token_field(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.staff_token.key}')
        res = self.client.get('/api/v1/manage/users/')
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        results = payload.get('results', payload if isinstance(payload, list) else [])
        self.assertTrue(results)
        for row in results:
            self.assertNotIn('token', row)

    def test_refresh_token_returns_token(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.staff_token.key}')
        res = self.client.post(f'/api/v1/manage/users/{self.user.id}/refresh-token/')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn('token', data)
        self.assertTrue(data['token'])

    def test_set_password_updates_user(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.staff_token.key}')
        res = self.client.post(
            f'/api/v1/manage/users/{self.user.id}/set-password/',
            {'password': 'AdminSet99!'},
            format='json',
        )
        self.assertEqual(res.status_code, 200, res.content)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('AdminSet99!'))
        self.assertFalse(Token.objects.filter(user=self.user).exists())
