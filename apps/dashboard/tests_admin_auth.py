"""Admin manage auth/login smoke tests."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class AdminAuthApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(
            username='admin_panel',
            password='pass-secure-1',
            is_staff=True,
        )
        Token.objects.create(user=self.staff)

    def test_login_and_me(self):
        login = self.client.post(
            '/api/v1/manage/auth/login/',
            {'username': 'admin_panel', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertEqual(login.status_code, 200)
        self.assertTrue(login.json().get('ok') or login.json().get('username'))
        token = Token.objects.get(user=self.staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        me = self.client.get('/api/v1/manage/auth/me/')
        self.assertEqual(me.status_code, 200)
        self.assertTrue(me.json().get('is_staff') or me.json().get('isStaff'))

    def test_non_staff_login_rejected(self):
        User.objects.create_user(username='not_staff', password='pass-secure-1')
        res = self.client.post(
            '/api/v1/manage/auth/login/',
            {'username': 'not_staff', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertIn(res.status_code, (400, 401, 403))
