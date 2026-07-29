"""Delete / mark OOS offers whose stored product_title is a wrong franchise/version."""
from __future__ import annotations

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.marketplace.models import Offer
from apps.marketplace.scraper.matching import console_mismatch, version_mismatch


def iter_mismatched_offers(queryset=None):
    """Yield (offer, reason) for rows with a clear version/console mismatch."""
    qs = queryset if queryset is not None else Offer.objects.select_related('game')
    for offer in qs.iterator(chunk_size=200):
        game = offer.game
        title = (offer.product_title or '').strip()
        if not title or not game:
            continue
        reason = version_mismatch(game.title, title)
        if not reason:
            reason = console_mismatch(game, title)
        if reason:
            yield offer, reason


class Command(BaseCommand):
    help = (
        'Find offers whose product_title is a different sequel/year/console '
        'than the catalog game (e.g. NBA 2K25 linked to 2K26).'
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply',
            action='store_true',
            help='Mark mismatched offers out of stock and clear product_url',
        )
        parser.add_argument('--game', type=str, help='Limit to one game id')
        parser.add_argument('--store', type=str, help='Limit to one store id')

    def handle(self, *args, **options):
        qs = Offer.objects.select_related('game').exclude(product_title='')
        if options.get('game'):
            qs = qs.filter(game_id=options['game'])
        if options.get('store'):
            qs = qs.filter(store_id=options['store'])

        bad = list(iter_mismatched_offers(qs))
        if not bad:
            self.stdout.write('No version-mismatched offers found.')
            return

        for offer, reason in bad:
            self.stdout.write(
                f'{offer.game_id} | {offer.store_id} | c{offer.capacity_id} | '
                f'{reason} | {(offer.product_title or "")[:80]}'
            )

        self.stdout.write(f'\nTotal mismatched: {len(bad)}')
        if not options.get('apply'):
            self.stdout.write('Dry-run only. Re-run with --apply to clear links.')
            return

        cleared = 0
        now = timezone.now()
        for offer, _reason in bad:
            offer.in_stock = False
            offer.product_url = ''
            offer.synced_at = now
            offer.save(update_fields=['in_stock', 'product_url', 'synced_at'])
            cleared += 1
        self.stdout.write(self.style.SUCCESS(f'Cleared {cleared} mismatched offers.'))
