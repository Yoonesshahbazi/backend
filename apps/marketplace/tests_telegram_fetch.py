"""Telegram fetch helpers — proxy URL rewriting for blocked hosts."""
from __future__ import annotations

from unittest.mock import MagicMock, patch

from django.test import SimpleTestCase, override_settings

from apps.marketplace.telegram_crawl import fetch as tg_fetch


class TelegramFetchProxyTests(SimpleTestCase):
    @override_settings()
    @patch.dict(
        'os.environ',
        {
            'TELEGRAM_FETCH_PROXY_URL': 'https://bot.example/tme',
            'TELEGRAM_FETCH_PROXY_TOKEN': 'secret',
        },
        clear=False,
    )
    @patch('apps.marketplace.telegram_crawl.fetch.requests.get')
    def test_fetch_uses_proxy_for_tme(self, mock_get: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.text = '<html></html>'
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        tg_fetch.fetch_channel_page('gameparadise_official')

        mock_get.assert_called_once()
        called_url = mock_get.call_args[0][0]
        headers = mock_get.call_args[1]['headers']
        self.assertTrue(called_url.startswith('https://bot.example/tme?url='))
        self.assertIn('t.me%2Fs%2Fgameparadise_official', called_url)
        self.assertEqual(headers.get('X-Tme-Proxy-Token'), 'secret')

    @patch('apps.marketplace.telegram_crawl.fetch.requests.get')
    def test_fetch_direct_when_no_proxy(self, mock_get: MagicMock) -> None:
        mock_resp = MagicMock()
        mock_resp.text = '<html></html>'
        mock_resp.raise_for_status = MagicMock()
        mock_get.return_value = mock_resp

        with patch.dict('os.environ', {'TELEGRAM_FETCH_PROXY_URL': ''}, clear=False):
            tg_fetch.fetch_channel_page('gameparadise_official')

        called_url = mock_get.call_args[0][0]
        self.assertEqual(called_url, 'https://t.me/s/gameparadise_official')
