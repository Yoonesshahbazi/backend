"""Seed a local-only dev user (SQLite). Not for production."""
from __future__ import annotations

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.accounts.models import Profile
from apps.marketplace.models import Offer, SyncMeta

User = get_user_model()

DEV_USERNAME = 'devlocal'
DEV_PASSWORD = 'LocalTest99!'
DEV_PHONE = '09120000000'


class Command(BaseCommand):
    help = 'Create/update local dev user for auth UI testing (DEBUG SQLite only).'

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError('seed_dev_local is DEBUG-only')
        user, created = User.objects.get_or_create(username=DEV_USERNAME)
        user.set_password(DEV_PASSWORD)
        user.is_staff = True
        user.is_superuser = True
        user.save()
        Profile.objects.update_or_create(user=user, defaults={'phone': DEV_PHONE})
        verb = 'Created' if created else 'Updated'
        self.stdout.write(
            self.style.SUCCESS(
                f'{verb} local dev user: username={DEV_USERNAME} phone={DEV_PHONE} '
                f'(password in seed_dev_local.py — local only)'
            )
        )

        # Homepage «به‌روزرسانی قیمت‌ها» needs SyncMeta; keep a local stamp.
        offer_count = Offer.objects.count()
        latest = (
            Offer.objects.order_by('-synced_at', '-updated_at')
            .values_list('synced_at', 'updated_at')
            .first()
            if offer_count
            else None
        )
        synced_at = (latest[0] or latest[1]) if latest else timezone.now()
        SyncMeta.objects.update_or_create(
            key='offers',
            defaults={
                'synced_at': synced_at,
                'offer_count': offer_count,
                'note': 'seed_dev_local',
            },
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'SyncMeta offers synced_at={synced_at} offer_count={offer_count}'
            )
        )
