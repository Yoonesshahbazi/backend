"""Store affiliate terms: live gate + public serializer masking."""
from __future__ import annotations

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from rest_framework.test import APIClient, APIRequestFactory

from apps.catalog.serializers import StoreSerializer
from apps.marketplace.models import Store


class AffiliateIsLiveTests(SimpleTestCase):
    def test_requires_enabled_active_and_code(self):
        store = Store(
            id='t',
            name='T',
            name_fa='ت',
            affiliate_enabled=True,
            contract_status=Store.CONTRACT_ACTIVE,
            referral_code='coremega',
        )
        self.assertTrue(store.affiliate_is_live())
        store.affiliate_enabled = False
        self.assertFalse(store.affiliate_is_live())
        store.affiliate_enabled = True
        store.contract_status = Store.CONTRACT_PAUSED
        self.assertFalse(store.affiliate_is_live())
        store.contract_status = Store.CONTRACT_ACTIVE
        store.referral_code = ''
        self.assertFalse(store.affiliate_is_live())


class AffiliatePublicSerializerTests(TestCase):
    def test_hides_code_unless_show_and_live(self):
        store = Store.objects.create(
            id='aff-store',
            name='Aff',
            name_fa='اف',
            referral_param='ref',
            referral_code='COREMEGA',
            affiliate_enabled=True,
            contract_status=Store.CONTRACT_ACTIVE,
            show_code_on_site=True,
            user_discount_percent=Decimal('5.00'),
            commission_percent=Decimal('8.00'),
        )
        req = APIRequestFactory().get('/')
        data = StoreSerializer(store, context={'request': req}).data
        self.assertTrue(data['affiliate_live'])
        self.assertTrue(data['show_code_on_site'])
        self.assertEqual(data['referral_code'], '')
        self.assertTrue(data['has_discount_code'])
        self.assertEqual(float(data['user_discount_percent']), 5.0)
        # commission must not leak on public serializer
        self.assertNotIn('commission_percent', data)

        store.show_code_on_site = False
        store.save(update_fields=['show_code_on_site'])
        data2 = StoreSerializer(store, context={'request': req}).data
        self.assertTrue(data2['affiliate_live'])
        self.assertFalse(data2['show_code_on_site'])
        self.assertEqual(data2['referral_code'], '')
        self.assertFalse(data2['has_discount_code'])


class StoreDiscountCodeApiTests(TestCase):
    def setUp(self):
        self.store = Store.objects.create(
            id='aff-code',
            name='Aff',
            name_fa='اف',
            referral_code='COREMEGA',
            affiliate_enabled=True,
            contract_status=Store.CONTRACT_ACTIVE,
            show_code_on_site=True,
        )
        self.user = get_user_model().objects.create_user(
            username='codeuser',
            password='LocalTest99!',
        )

    def test_guest_does_not_receive_the_code(self):
        response = APIClient().get('/api/v1/stores/aff-code/discount-code/')
        self.assertEqual(response.status_code, 401)
        self.assertNotIn('COREMEGA', response.content.decode())

    def test_logged_in_user_receives_the_code(self):
        client = APIClient()
        client.force_authenticate(user=self.user)
        response = client.get('/api/v1/stores/aff-code/discount-code/')
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body.get('referralCode') or body.get('referral_code'), 'COREMEGA')
