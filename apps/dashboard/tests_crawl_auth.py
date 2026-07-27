"""Admin manage API: crawl-trigger token + staff gates for telegram channels."""
from __future__ import annotations

import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.marketplace.models import Store, TelegramCrawlChannel

User = get_user_model()

_CRAWL_ENV = patch.dict(os.environ, {'CRAWL_TRIGGER_TOKEN': 'test-crawl-token-xyz'})


@override_settings(
    SECURE_SSL_REDIRECT=False,
    SECURE_HSTS_SECONDS=0,
)
@_CRAWL_ENV
class TelegramChannelCrawlAuthTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(
            username='admin_crawl',
            password='pass-secure-1',
            is_staff=True,
        )
        self.staff_token = Token.objects.create(user=self.staff)
        self.user = User.objects.create_user(
            username='plain_crawl',
            password='pass-secure-1',
            is_staff=False,
        )
        Token.objects.create(user=self.user)
        store = Store.objects.create(
            id='tg-testchan',
            name='Test Chan',
            name_fa='تست',
            store_kind=Store.KIND_PHYSICAL,
            is_active=True,
            crawler_enabled=False,
            url='https://t.me/testchan',
            telegram_url='https://t.me/testchan',
        )
        self.channel = TelegramCrawlChannel.objects.create(
            username='testchan',
            title='Test Chan',
            enabled=True,
            store=store,
        )

    def test_list_channels_rejects_anonymous(self):
        res = self.client.get('/api/v1/manage/telegram-channels/')
        self.assertIn(res.status_code, (401, 403))

    def test_list_channels_rejects_non_staff_without_token(self):
        plain = Token.objects.get(user=self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {plain.key}')
        res = self.client.get('/api/v1/manage/telegram-channels/?enabled=1')
        self.assertIn(res.status_code, (401, 403))

    def test_list_channels_allows_crawl_trigger_token(self):
        res = self.client.get(
            '/api/v1/manage/telegram-channels/?enabled=1',
            HTTP_X_CRAWL_TRIGGER_TOKEN='test-crawl-token-xyz',
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        rows = data.get('results', data if isinstance(data, list) else [])
        usernames = {r.get('username') for r in rows}
        self.assertIn('testchan', usernames)

    def test_list_channels_allows_staff(self):
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.staff_token.key}')
        res = self.client.get('/api/v1/manage/telegram-channels/')
        self.assertEqual(res.status_code, 200)

    def test_sync_rejects_wrong_crawl_token(self):
        res = self.client.post(
            f'/api/v1/manage/telegram-channels/{self.channel.id}/sync/',
            {},
            format='json',
            HTTP_X_CRAWL_TRIGGER_TOKEN='wrong-token',
        )
        self.assertIn(res.status_code, (401, 403))
