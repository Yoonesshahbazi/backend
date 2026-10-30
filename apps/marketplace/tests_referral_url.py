"""Unit tests for outbound destination enrichment (referral + cm_click)."""
from __future__ import annotations

from django.test import SimpleTestCase

from apps.marketplace.click_views import enrich_destination_url


class EnrichDestinationUrlTests(SimpleTestCase):
    def test_adds_referral_and_cm_click(self):
        out = enrich_destination_url(
            'https://shop.example/p/1',
            'tok-1',
            referral_param='ref',
            referral_code='coremega',
        )
        self.assertIn('ref=coremega', out)
        self.assertIn('cm_click=tok-1', out)

    def test_skips_empty_code(self):
        out = enrich_destination_url(
            'https://shop.example/p/1',
            'tok-2',
            referral_param='ref',
            referral_code='',
        )
        self.assertNotIn('ref=', out)
        self.assertIn('cm_click=tok-2', out)

    def test_does_not_overwrite_existing_param(self):
        out = enrich_destination_url(
            'https://shop.example/p/1?ref=other',
            'tok-3',
            referral_param='ref',
            referral_code='coremega',
        )
        self.assertIn('ref=other', out)
        self.assertNotIn('ref=coremega', out)
