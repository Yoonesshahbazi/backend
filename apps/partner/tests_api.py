"""Partner panel API smoke tests."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.marketplace.models import Store, StorePartnerAccess
from apps.partner.services import _make_game_id, _parse_platforms, partner_panel_url

User = get_user_model()


class PartnerServiceHelperTests(SimpleTestCase):
    def test_make_game_id_and_platforms(self):
        self.assertTrue(_make_game_id('EA FC 25', 'playstation').startswith('ps-'))
        self.assertEqual(_parse_platforms('ps5,ps4', 'playstation'), ['ps5', 'ps4'])
        self.assertEqual(_parse_platforms([], 'xbox'), ['xbox'])

    @override_settings(PARTNER_ORIGIN='https://vendure-cormega.ir')
    def test_partner_panel_url(self):
        url = partner_panel_url('abc-invite')
        self.assertIn('/login?invite=abc-invite', url)
        self.assertTrue(url.startswith('https://vendure-cormega.ir'))


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class PartnerAuthApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.store = Store.objects.create(
            id='partner-shop',
            name='Partner Shop',
            name_fa='فروشگاه پارتنر',
            store_kind=Store.KIND_PHYSICAL,
            is_active=True,
            crawler_enabled=False,
            url='https://t.me/partnershop',
        )
        self.user = User.objects.create_user(
            username='partner_user',
            password='pass-secure-1',
        )
        StorePartnerAccess.objects.create(
            store=self.store,
            user=self.user,
            is_active=True,
        )
        self.token = Token.objects.create(user=self.user)

    def test_login_ok(self):
        res = self.client.post(
            '/api/v1/partner/auth/login/',
            {'username': 'partner_user', 'password': 'pass-secure-1'},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get('ok'))
        self.assertEqual((data.get('store') or {}).get('id'), 'partner-shop')

    def test_login_rejects_wrong_password(self):
        res = self.client.post(
            '/api/v1/partner/auth/login/',
            {'username': 'partner_user', 'password': 'wrong-pass'},
            format='json',
        )
        self.assertEqual(res.status_code, 400)

    def test_dashboard_requires_partner_auth(self):
        res = self.client.get('/api/v1/partner/dashboard/')
        self.assertIn(res.status_code, (401, 403))

    def test_dashboard_ok_with_token(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        res = self.client.get('/api/v1/partner/dashboard/')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue('gamesActive' in data or 'games_active' in data)
        self.assertTrue('offersTotal' in data or 'offers_total' in data)

    def test_me_and_ad_requests(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        me = self.client.get('/api/v1/partner/auth/me/')
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()['store']['id'], 'partner-shop')
        ads = self.client.get('/api/v1/partner/ad-requests/')
        self.assertEqual(ads.status_code, 200)
        self.assertIn('results', ads.json())
