"""seed_affiliate_demo: affiliate store + no-discount contrast game."""
from decimal import Decimal

from django.core.management import call_command
from django.test import TestCase

from apps.marketplace.models import Capacity, Game, Offer, Store, StoreGame


class SeedAffiliateDemoTests(TestCase):
    def setUp(self):
        Capacity.objects.get_or_create(
            id=3,
            defaults={
                'label': 'ظرفیت ۳',
                'short': '۳',
                'description': 'online',
                'sort_order': 3,
            },
        )
        self.aff = Store.objects.create(
            id='yungcenter',
            name='Yung',
            name_fa='یانگ سنتر',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com/y',
        )
        self.plain = Store.objects.create(
            id='hajigame',
            name='Haji',
            name_fa='حاجی گیم',
            store_kind=Store.KIND_ONLINE,
            is_active=True,
            url='https://example.com/h',
            show_code_on_site=True,
            affiliate_enabled=True,
            referral_code='TEMP',
            user_discount_percent=Decimal('5'),
        )
        self.game = Game.objects.create(
            id='ps-ac-shadows',
            title='AC Shadows',
            title_fa='اسسینز کرید شدوز',
            console='playstation',
            platforms=['ps5'],
        )

    def test_seeds_affiliate_and_no_discount_contrast_game(self):
        call_command('seed_affiliate_demo')
        self.aff.refresh_from_db()
        self.plain.refresh_from_db()
        self.assertTrue(self.aff.show_code_on_site)
        self.assertEqual(self.aff.referral_code, 'COREMEGA')
        self.assertEqual(self.aff.user_discount_percent, Decimal('5'))

        self.assertFalse(self.plain.show_code_on_site)
        self.assertFalse(self.plain.affiliate_enabled)
        self.assertEqual(self.plain.user_discount_percent, Decimal('0'))

        offer = Offer.objects.get(game=self.game, store=self.plain)
        self.assertTrue(offer.in_stock)
        self.assertGreater(offer.price, 0)
        self.assertTrue(
            StoreGame.objects.filter(
                store=self.plain, game=self.game, is_active=True
            ).exists()
        )
