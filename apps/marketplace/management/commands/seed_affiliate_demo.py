"""Enable a demo affiliate store for local UI/API review (SQLite).

Also seeds a contrast game with price but NO on-site discount code UI.
"""
from __future__ import annotations

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.marketplace.models import Capacity, Game, Offer, Store, StoreGame


class Command(BaseCommand):
    help = (
        'Activate affiliate demo on a store + seed one no-discount game for UI contrast.'
    )

    def add_arguments(self, parser):
        parser.add_argument('--store', default='', help='Store id slug')
        parser.add_argument('--code', default='COREMEGA', help='Referral code shown to users')
        parser.add_argument('--discount', default='5', help='User discount percent')
        parser.add_argument('--commission', default='8', help='Commission percent')
        parser.add_argument(
            '--no-discount-game',
            default='ps-ac-shadows',
            help='Game id that gets a price without affiliate code UI',
        )
        parser.add_argument(
            '--no-discount-store',
            default='hajigame',
            help='Store id used for the no-discount contrast offer',
        )

    def handle(self, *args, **options):
        store_id = (options.get('store') or '').strip()
        store = None
        if store_id:
            store = Store.objects.filter(id=store_id).first()
        if store is None:
            store = Store.objects.filter(id='yungcenter', is_active=True).first()
        if store is None:
            store = (
                Store.objects.filter(is_active=True, store_kind=Store.KIND_ONLINE)
                .order_by('id')
                .first()
            )
        if store is None:
            self.stderr.write('No store found to configure.')
            return

        store.referral_param = store.referral_param or 'ref'
        store.referral_code = str(options['code']).strip() or 'COREMEGA'
        store.affiliate_enabled = True
        store.show_code_on_site = True
        store.user_discount_percent = Decimal(str(options['discount']))
        store.commission_percent = Decimal(str(options['commission']))
        store.hold_days = 14
        store.contract_status = Store.CONTRACT_ACTIVE
        store.settlement_notes = (
            store.settlement_notes
            or 'دمو لوکال — کارت تست / تماس: ۰۹۱۲۰۰۰۰۰۰'
        )
        store.save()
        self.stdout.write(
            self.style.SUCCESS(
                f'Affiliate live on {store.id}: code={store.referral_code} '
                f'discount={store.user_discount_percent}% '
                f'commission={store.commission_percent}%'
            )
        )

        self._seed_no_discount_game(
            game_id=str(options['no_discount_game']).strip() or 'ps-ac-shadows',
            store_id=str(options['no_discount_store']).strip() or 'hajigame',
        )

    def _seed_no_discount_game(self, *, game_id: str, store_id: str) -> None:
        game = Game.objects.filter(id=game_id).first()
        plain_store = Store.objects.filter(id=store_id, is_active=True).first()
        if game is None:
            self.stderr.write(f'No-discount game not found: {game_id}')
            return
        if plain_store is None:
            self.stderr.write(f'No-discount store not found: {store_id}')
            return

        # Keep this store free of on-site discount chrome.
        plain_store.show_code_on_site = False
        plain_store.affiliate_enabled = False
        plain_store.user_discount_percent = Decimal('0')
        plain_store.save()

        capacity = Capacity.objects.filter(id=3).first() or Capacity.objects.order_by(
            'id'
        ).first()
        if capacity is None:
            self.stderr.write('No capacity rows — cannot seed no-discount offer.')
            return

        sg, _ = StoreGame.objects.get_or_create(
            store=plain_store,
            game=game,
            defaults={'is_active': True},
        )
        if not sg.is_active:
            sg.is_active = True
            sg.save(update_fields=['is_active', 'updated_at'])

        offer, created = Offer.objects.update_or_create(
            store_game=sg,
            capacity=capacity,
            defaults={
                'store': plain_store,
                'game': game,
                'price': 2_490_000,
                'in_stock': True,
                'product_url': plain_store.url or 'https://example.com/',
                'product_title': game.title_fa or game.title or game.id,
                'synced_at': timezone.now(),
            },
        )
        # Ensure denormalized FKs
        offer.store = plain_store
        offer.game = game
        offer.save()

        self.stdout.write(
            self.style.SUCCESS(
                f'No-discount contrast: {game.id} @ {plain_store.id} '
                f'c{capacity.id} price={offer.price} '
                f'({"created" if created else "updated"}) — no star/code UI'
            )
        )
