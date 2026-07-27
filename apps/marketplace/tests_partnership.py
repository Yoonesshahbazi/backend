"""Tests for public partnership application validation."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.marketplace.partnership_views import PartnershipCreateSerializer


def _base(**overrides):
    data = {
        'kind': 'physical',
        'representative_name': 'Ali',
        'phone': '09121234567',
        'store_name': 'Coremega Shop',
        'website': '',
        'telegram_channel': '@coremega_game',
        'postal_address': 'Tehran',
        'delivery_days': 2,
        'consoles': ['ps5'],
        'terms_accepted': True,
    }
    data.update(overrides)
    return data


class PartnershipCreateSerializerTests(SimpleTestCase):
    def test_physical_requires_telegram_channel(self):
        ser = PartnershipCreateSerializer(data=_base(telegram_channel=''))
        self.assertFalse(ser.is_valid())
        self.assertIn('telegram_channel', ser.errors)

    def test_physical_accepts_telegram_username(self):
        ser = PartnershipCreateSerializer(data=_base(telegram_channel='@coremega_game'))
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertEqual(ser.validated_data['telegram_channel'], 'coremega_game')

    def test_online_requires_website_and_allows_optional_telegram(self):
        ser = PartnershipCreateSerializer(
            data=_base(
                kind='online',
                website='coremega.ir',
                telegram_channel='',
                postal_address='',
            )
        )
        self.assertTrue(ser.is_valid(), ser.errors)
        self.assertTrue(ser.validated_data['website'].startswith('https://'))

    def test_online_rejects_missing_website(self):
        ser = PartnershipCreateSerializer(
            data=_base(kind='online', website='', telegram_channel='', postal_address='')
        )
        self.assertFalse(ser.is_valid())
        self.assertIn('website', ser.errors)

    def test_rejects_invalid_telegram_username(self):
        ser = PartnershipCreateSerializer(data=_base(telegram_channel='@@bad'))
        self.assertFalse(ser.is_valid())
        self.assertIn('telegram_channel', ser.errors)
