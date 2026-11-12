"""Guest outbound click intent (login not required)."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.marketplace.models import OutboundClick, Store

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class GuestOutboundClickTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.store = Store.objects.create(
            id='guest-store',
            name='Guest Store',
            name_fa='فروشگاه مهمان',
            is_active=True,
        )
        Game.objects.create(
            id='ps-guest-game',
            title='Guest Game',
            title_fa='بازی مهمان',
            console='playstation',
            legal_account=True,
        )

    def test_guest_can_create_outbound_intent(self):
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'gameId': 'ps-guest-game',
                'url': 'https://shop.example/item',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertTrue(data.get('ok'))
        self.assertFalse(data.get('attributed'))
        self.assertIn('/go/', data.get('goUrl') or '')
        click = OutboundClick.objects.get(token=data['token'])
        self.assertIsNone(click.user_id)
        self.assertEqual(click.status, OutboundClick.STATUS_PENDING)

    def test_logged_in_user_still_attributed(self):
        user = User.objects.create_user(username='click_user', password='PassSecure99!')
        self.client.force_authenticate(user=user)
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item2',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        data = res.json()
        self.assertTrue(data.get('attributed'))
        click = OutboundClick.objects.get(token=data['token'])
        self.assertEqual(click.user_id, user.id)
        self.assertEqual(click.username, 'click_user')

    def _activate_affiliate(self):
        self.store.referral_param = 'ref'
        self.store.referral_code = 'coremega'
        self.store.affiliate_enabled = True
        self.store.contract_status = Store.CONTRACT_ACTIVE
        self.store.save(
            update_fields=[
                'referral_param',
                'referral_code',
                'affiliate_enabled',
                'contract_status',
            ]
        )

    def test_outbound_skips_referral_when_affiliate_not_live(self):
        self.store.referral_code = 'coremega'
        self.store.affiliate_enabled = False
        self.store.contract_status = Store.CONTRACT_DRAFT
        self.store.save(
            update_fields=['referral_code', 'affiliate_enabled', 'contract_status']
        )
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item3',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        dest = res.json().get('destinationUrl') or ''
        self.assertNotIn('ref=coremega', dest)
        self.assertIn('cm_click=', dest)

    def test_outbound_appends_store_referral_when_affiliate_live(self):
        self._activate_affiliate()
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item3',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        dest = res.json().get('destinationUrl') or ''
        self.assertIn('ref=coremega', dest)
        self.assertIn('cm_click=', dest)

    def test_outbound_keeps_existing_referral_query(self):
        self._activate_affiliate()
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item4?ref=partner-already',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        dest = res.json().get('destinationUrl') or ''
        self.assertIn('ref=partner-already', dest)
        self.assertNotIn('ref=coremega', dest)
        self.assertIn('cm_click=', dest)

    def test_outbound_stores_visitor_key_and_internal_mark(self):
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item-key',
                'visitorKey': 'visitor-key-1234',
                'internal': True,
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        click = OutboundClick.objects.get(token=res.json()['token'])
        self.assertEqual(click.visitor_key, 'visitor-key-1234')
        self.assertTrue(click.is_internal)
        self.assertEqual(click.status, OutboundClick.STATUS_PENDING)

    def test_outbound_drops_short_visitor_key(self):
        res = self.client.post(
            '/api/v1/clicks/outbound/',
            {
                'storeId': 'guest-store',
                'url': 'https://shop.example/item-short',
                'visitorKey': 'short',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        click = OutboundClick.objects.get(token=res.json()['token'])
        self.assertEqual(click.visitor_key, '')
        self.assertFalse(click.is_internal)
