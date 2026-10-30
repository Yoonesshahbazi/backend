"""Public site API: partnerships, cart, catalog filters, blog, auth."""
from __future__ import annotations

import uuid

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.accounts.models import Profile
from apps.common.models import BlogPost, SitePage
from apps.marketplace.models import Capacity, Offer, Store, StoreGame, SyncMeta

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class PartnershipHttpTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_create_physical_partnership(self):
        res = self.client.post(
            '/api/v1/partnerships/',
            {
                'kind': 'physical',
                'representativeName': 'Ali',
                'phone': '09121234567',
                'storeName': 'Shop HTTP Test',
                'telegramChannel': '@http_test_chan',
                'postalAddress': 'Tehran',
                'deliveryDays': 2,
                'consoles': ['ps5'],
                'termsAccepted': True,
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertIn('id', res.json())

    def test_rejects_physical_without_telegram(self):
        res = self.client.post(
            '/api/v1/partnerships/',
            {
                'kind': 'physical',
                'representativeName': 'Ali',
                'phone': '09121234567',
                'storeName': 'No TG',
                'telegramChannel': '',
                'postalAddress': 'Tehran',
                'deliveryDays': 2,
                'termsAccepted': True,
                'consoles': ['ps5'],
            },
            format='json',
        )
        self.assertEqual(res.status_code, 400)


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class CartOptimizeApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Capacity.objects.get_or_create(
            id=2,
            defaults={
                'label': 'Hybrid',
                'short': '2',
                'description': 'c2',
                'sort_order': 2,
            },
        )
        self.game = Game.objects.create(
            id='ps-cart-demo',
            title='Cart Demo',
            title_fa='دمو سبد',
            console='playstation',
            platforms=['ps5'],
        )
        self.store = Store.objects.create(
            id='cart-store',
            name='Cart Store',
            name_fa='فروشگاه سبد',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com',
        )
        sg = StoreGame.objects.create(store=self.store, game=self.game, is_active=True)
        Offer.objects.create(
            store_game=sg,
            store=self.store,
            game=self.game,
            capacity_id=2,
            price=250_000,
            in_stock=True,
        )

    def test_empty_cart(self):
        res = self.client.post('/api/v1/cart/optimize/', {'items': []}, format='json')
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json().get('plans'), [])

    def test_optimize_finds_plan(self):
        res = self.client.post(
            '/api/v1/cart/optimize/',
            {'items': [{'gameId': 'ps-cart-demo', 'capacity': 2}]},
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get('plans'))
        self.assertIsNotNone(data.get('recommended'))


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class PublicCatalogBlogTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Game.objects.create(
            id='ps-public-demo',
            title='Public Demo',
            title_fa='دمو عمومی',
            console='playstation',
            platforms=['ps5'],
            trending=True,
        )
        SitePage.objects.update_or_create(
            key='test-about-page',
            defaults={'title': 'About Test', 'body_html': '<p>ok</p>'},
        )
        BlogPost.objects.update_or_create(
            slug='hello-blog-test',
            defaults={
                'source_url': 'https://example.com/hello-blog-test',
                'title': 'Hello',
                'title_fa': 'سلام',
                'excerpt': 's',
                'body_fa': 'b',
                'is_published': True,
                'published_at': timezone.now(),
            },
        )

    def test_game_search_and_detail(self):
        search = self.client.get('/api/v1/games/search/', {'q': 'Public'})
        self.assertEqual(search.status_code, 200)
        detail = self.client.get('/api/v1/games/ps-public-demo/')
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json().get('id'), 'ps-public-demo')

    def test_stores_and_capacities(self):
        self.assertEqual(self.client.get('/api/v1/stores/').status_code, 200)
        self.assertEqual(self.client.get('/api/v1/capacities/').status_code, 200)

    def test_store_detail_active_and_404(self):
        Store.objects.create(
            id='hajigame',
            name='HajiGame',
            name_fa='حاجی گیم',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://hajigame.ir/',
        )
        Store.objects.create(
            id='ghost-store',
            name='Ghost',
            name_fa='غیرفعال',
            store_kind=Store.KIND_ONLINE,
            is_active=False,
            url='https://example.com/',
        )
        ok = self.client.get('/api/v1/stores/hajigame/')
        self.assertEqual(ok.status_code, 200)
        body = ok.json()
        self.assertEqual(body.get('id'), 'hajigame')
        self.assertEqual(body.get('nameFa') or body.get('name_fa'), 'حاجی گیم')
        self.assertEqual(
            self.client.get('/api/v1/stores/ghost-store/').status_code,
            404,
        )
        self.assertEqual(
            self.client.get('/api/v1/stores/missing-store/').status_code,
            404,
        )

    def test_blog_and_page(self):
        self.assertEqual(self.client.get('/api/v1/blog/').status_code, 200)
        page = self.client.get('/api/v1/pages/test-about-page/')
        self.assertEqual(page.status_code, 200)
        post = self.client.get('/api/v1/blog/hello-blog-test/')
        self.assertEqual(post.status_code, 200)


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class PublicAuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()

    def test_register_and_me(self):
        suffix = uuid.uuid4().hex[:8]
        username = f'site_user_{suffix}'
        phone = f'0912{int(suffix[:7], 16) % 10_000_000:07d}'
        reg = self.client.post(
            '/api/v1/auth/register/',
            {
                'username': username,
                'phone': phone,
                'firstName': 'Ali',
                'lastName': 'Test',
                'password': 'PassSecure99!',
                'passwordConfirm': 'PassSecure99!',
            },
            format='json',
        )
        self.assertEqual(reg.status_code, 201, reg.content)
        user = User.objects.get(username=username)
        token = Token.objects.get(user=user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        me = self.client.get('/api/v1/auth/me/')
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json().get('username'), username)

    def test_login_ok(self):
        User.objects.create_user(username='login_ok_user', password='PassSecure99!')
        res = self.client.post(
            '/api/v1/auth/login/',
            {'username': 'login_ok_user', 'password': 'PassSecure99!'},
            format='json',
        )
        self.assertEqual(res.status_code, 200, res.content)
        self.assertTrue(res.json().get('ok'))

    def test_anonymous_me_is_200_not_401(self):
        res = self.client.get('/api/v1/auth/me/')
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json().get('username'))

    def test_stale_cookie_me_is_200_not_401(self):
        self.client.cookies['cm_auth_user'] = 'not-a-real-token'
        res = self.client.get('/api/v1/auth/me/')
        self.assertEqual(res.status_code, 200)
        self.assertFalse(res.json().get('username'))

    def test_change_password_guest_with_username(self):
        User.objects.create_user(username='guest_pw_user', password='OldPass99!')
        res = self.client.post(
            '/api/v1/auth/change-password/',
            {
                'username': 'guest_pw_user',
                'oldPassword': 'OldPass99!',
                'newPassword': 'NewPass99!',
                'newPasswordConfirm': 'NewPass99!',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 200, res.content)
        user = User.objects.get(username='guest_pw_user')
        self.assertTrue(user.check_password('NewPass99!'))

    def test_change_password_guest_wrong_old_password(self):
        User.objects.create_user(username='guest_pw_bad', password='OldPass99!')
        res = self.client.post(
            '/api/v1/auth/change-password/',
            {
                'username': 'guest_pw_bad',
                'oldPassword': 'wrong',
                'newPassword': 'NewPass99!',
                'newPasswordConfirm': 'NewPass99!',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 400)

    def test_forgot_password_with_matching_phone(self):
        user = User.objects.create_user(username='forgot_user', password='OldPass99!')
        Profile.objects.create(user=user, phone='09121112233')
        res = self.client.post(
            '/api/v1/auth/forgot-password/',
            {
                'username': 'forgot_user',
                'phone': '09121112233',
                'newPassword': 'NewPass99!',
                'newPasswordConfirm': 'NewPass99!',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 200, res.content)
        user.refresh_from_db()
        self.assertTrue(user.check_password('NewPass99!'))

    def test_forgot_password_rejects_wrong_phone(self):
        user = User.objects.create_user(username='forgot_bad', password='OldPass99!')
        Profile.objects.create(user=user, phone='09121112233')
        res = self.client.post(
            '/api/v1/auth/forgot-password/',
            {
                'username': 'forgot_bad',
                'phone': '09129998877',
                'newPassword': 'NewPass99!',
                'newPasswordConfirm': 'NewPass99!',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 400)
        user.refresh_from_db()
        self.assertTrue(user.check_password('OldPass99!'))

    def test_forgot_password_returns_503_when_db_read_only(self):
        from unittest.mock import patch

        from django.db import DatabaseError

        user = User.objects.create_user(username='forgot_ro', password='OldPass99!')
        Profile.objects.create(user=user, phone='09121112233')
        with patch.object(User, 'save', side_effect=DatabaseError('read-only transaction')):
            res = self.client.post(
                '/api/v1/auth/forgot-password/',
                {
                    'username': 'forgot_ro',
                    'phone': '09121112233',
                    'newPassword': 'NewPass99!',
                    'newPasswordConfirm': 'NewPass99!',
                },
                format='json',
            )
        self.assertEqual(res.status_code, 503, res.content)
        self.assertIn('فقط‌خواندنی', res.json().get('detail', ''))
        user.refresh_from_db()
        self.assertTrue(user.check_password('OldPass99!'))


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class SyncMetaApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        SyncMeta.objects.filter(key='offers').delete()

    def test_derives_sync_meta_from_offers_when_row_missing(self):
        Capacity.objects.get_or_create(
            id=1,
            defaults={
                'label': 'Online',
                'short': '1',
                'description': 'c1',
                'sort_order': 1,
            },
        )
        game = Game.objects.create(
            id='ps-sync-meta',
            title='Sync Meta',
            title_fa='سینک',
            console='playstation',
            platforms=['ps5'],
            legal_account=True,
        )
        store = Store.objects.create(
            id='sync-store',
            name='Sync Store',
            name_fa='سینک',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com/',
        )
        sg = StoreGame.objects.create(store=store, game=game, is_active=True)
        stamp = timezone.now()
        Offer.objects.create(
            store_game=sg,
            game=game,
            store=store,
            capacity_id=1,
            price=1000,
            in_stock=True,
            synced_at=stamp,
        )

        res = self.client.get('/api/v1/meta/sync/')
        self.assertEqual(res.status_code, 200, res.content)
        body = res.json()
        self.assertEqual(body.get('offerCount'), 1)
        self.assertTrue(body.get('syncedAt'))
        meta = SyncMeta.objects.get(key='offers')
        self.assertEqual(meta.offer_count, 1)
        self.assertIsNotNone(meta.synced_at)
