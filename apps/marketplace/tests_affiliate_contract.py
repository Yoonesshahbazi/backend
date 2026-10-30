from decimal import Decimal

from django.test import SimpleTestCase

from apps.marketplace.affiliate_contract import render_store_agreement
from apps.marketplace.models import Store


class AffiliateContractRenderTests(SimpleTestCase):
    def test_renders_dynamic_fields(self):
        store = Store(
            id='demo',
            name='Demo',
            name_fa='دمو شاپ',
            referral_param='ref',
            referral_code='COREMEGA',
            affiliate_enabled=True,
            show_code_on_site=True,
            user_discount_percent=Decimal('5'),
            commission_percent=Decimal('8'),
            hold_days=14,
            contract_status=Store.CONTRACT_ACTIVE,
            settlement_notes='کارت ۱۲۳',
        )
        text = render_store_agreement(store, contract_start_date='1405-08-08')
        self.assertIn('دمو شاپ', text)
        self.assertIn('COREMEGA', text)
        self.assertIn('5', text)
        self.assertIn('8', text)
        self.assertIn('کارت ۱۲۳', text)
        self.assertIn('active', text)
