from django.core.management.base import BaseCommand

from apps.catalog.services_covers import sanitize_game_covers


class Command(BaseCommand):
    help = (
        'Clear Telegram/telesco shop promo covers, then fill empty covers '
        'from sibling editions or local /covers files (no Steam/PS scraping).'
    )

    def handle(self, *args, **options):
        summary = sanitize_game_covers(log=lambda m: self.stdout.write(str(m)))
        self.stdout.write(self.style.SUCCESS(str(summary)))
