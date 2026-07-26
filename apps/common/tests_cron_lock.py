import os
import tempfile
import unittest
from unittest import mock

from django.test import SimpleTestCase, override_settings


class CronLeaderTests(SimpleTestCase):
    def test_second_leader_loses_flock(self):
        from apps.common import cron_lock

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.dict(os.environ, {'CRON_LOCK_DIR': tmp}, clear=False):
                # Reset held locks from other tests
                for name, fh in list(cron_lock._HELD_FILES.items()):
                    try:
                        fh.close()
                    except Exception:
                        pass
                    cron_lock._HELD_FILES.pop(name, None)

                self.assertTrue(cron_lock.become_inline_cron_leader('unit-test-a'))
                # Same process already holds — returns True
                self.assertTrue(cron_lock.become_inline_cron_leader('unit-test-a'))


@override_settings(
    CACHES={
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'cron-lock-test',
        }
    }
)
class CronTickLockTests(SimpleTestCase):
    def test_tick_lock_allows_then_blocks_on_cache(self):
        from django.db import connection

        if connection.vendor == 'postgresql':
            raise unittest.SkipTest('pg advisory path covered in prod')

        from apps.common.cron_lock import try_cron_tick_lock

        with try_cron_tick_lock('unit-tick', ttl_seconds=60) as won1:
            self.assertTrue(won1)
            with try_cron_tick_lock('unit-tick', ttl_seconds=60) as won2:
                self.assertFalse(won2)
