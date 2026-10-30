"""Seed a local-only dev user (SQLite). Not for production."""
from __future__ import annotations

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

from apps.accounts.models import Profile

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
