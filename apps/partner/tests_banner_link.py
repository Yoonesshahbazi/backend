"""Tests for partner ad banner destination link normalization."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.partner.views import normalize_banner_link


class NormalizeBannerLinkTests(SimpleTestCase):
    def test_empty_is_required(self):
        with self.assertRaises(ValueError):
            normalize_banner_link('')

    def test_telegram_username_and_tme_url(self):
        self.assertEqual(
            normalize_banner_link('@coremega_game'),
            'https://t.me/coremega_game',
        )
        self.assertEqual(
            normalize_banner_link('https://t.me/coremega_game'),
            'https://t.me/coremega_game',
        )

    def test_website_gets_https_prefix(self):
        self.assertEqual(normalize_banner_link('coremega.ir'), 'https://coremega.ir')
        self.assertEqual(
            normalize_banner_link('https://coremega.ir/shop'),
            'https://coremega.ir/shop',
        )

    def test_bare_word_without_dot_rejected(self):
        with self.assertRaises(ValueError):
            normalize_banner_link('notalink')
