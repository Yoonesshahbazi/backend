"""Local seed_dev_local creates a staff user (DEBUG only)."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings

from apps.marketplace.models import SyncMeta

User = get_user_model()


@override_settings(DEBUG=True)
class SeedDevLocalTests(TestCase):
    def test_creates_staff_devlocal(self):
        call_command('seed_dev_local')
        user = User.objects.get(username='devlocal')
        self.assertTrue(user.check_password('LocalTest99!'))
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        meta = SyncMeta.objects.get(key='offers')
        self.assertIsNotNone(meta.synced_at)

    def test_refuses_when_not_debug(self):
        with override_settings(DEBUG=False):
            with self.assertRaises(CommandError):
                call_command('seed_dev_local')
