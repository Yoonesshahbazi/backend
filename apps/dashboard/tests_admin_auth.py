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

    def test_login_ignores_empty_token_header(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token')
        res = self.client.post(
            '/api/v1/manage/auth/login/',
            {'username': 'admin_panel', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('ok'))

    def test_login_ignores_null_token_header(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token null')
        res = self.client.post(
            '/api/v1/manage/auth/login/',
            {'username': 'admin_panel', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get('ok'))

    def test_me_ignores_empty_token_header_and_uses_cookie(self):
        login = self.client.post(
            '/api/v1/manage/auth/login/',
            {'username': 'admin_panel', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertEqual(login.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION='Token')
        me = self.client.get(
            '/api/v1/manage/auth/me/',
            HTTP_SEC_FETCH_SITE='same-origin',
        )
        self.assertEqual(me.status_code, 200)
        self.assertTrue(me.json().get('isStaff') or me.json().get('is_staff'))

    def test_empty_token_header_is_not_invalid_header_401(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token')
        me = self.client.get('/api/v1/manage/auth/me/')
        self.assertEqual(me.status_code, 401)
        self.assertNotIn('هدر', me.json().get('detail') or '')
