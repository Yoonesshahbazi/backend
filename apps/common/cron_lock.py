"""
Leader election + tick locks for in-process crons.

Problem: gunicorn --workers N runs AppConfig.ready() in every worker, so
OFFERS_CRON_INLINE / BLOG_CRON_INLINE would start N duplicate threads.

Solution:
1) become_inline_cron_leader(name) — non-blocking flock on /tmp (same host)
2) try_cron_tick_lock(name) — Postgres advisory lock (multi-replica safe) or
   cache.add fallback
"""
from __future__ import annotations

import atexit
import hashlib
import logging
import os
from contextlib import contextmanager
from typing import Iterator

logger = logging.getLogger(__name__)

_HELD_FILES: dict[str, object] = {}


def _lock_path(name: str) -> str:
    safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in name)[:80]
    base = os.environ.get('CRON_LOCK_DIR', '/tmp').rstrip('/') or '/tmp'
    return f'{base}/coremega-cron-{safe}.lock'


def become_inline_cron_leader(name: str) -> bool:
    """
    Return True only in the first process that wins the flock.
    Keep the FD open for the lifetime of the process.
    """
    if name in _HELD_FILES:
        return True
    # Explicit override for dedicated cron containers
    forced = (os.environ.get('CRON_LEADER') or '').strip()
    if forced in ('0', 'false', 'False', 'no', 'NO'):
        return False
    if forced in ('1', 'true', 'True', 'yes', 'YES'):
        # Still take flock so a misconfigured multi-leader is visible in logs
        pass

    path = _lock_path(name)
    try:
        os.makedirs(os.path.dirname(path) or '/tmp', exist_ok=True)
    except Exception:
        pass

    try:
        import fcntl
    except ImportError:
        # Windows / exotic — allow start (single-process local)
        logger.warning('fcntl unavailable; allowing cron leader for %s', name)
        return True

    try:
        fh = open(path, 'a+', encoding='utf-8')
        fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        try:
            fh.close()  # type: ignore[name-defined]
        except Exception:
            pass
        logger.info('cron leader skipped for %s (another worker holds lock)', name)
        return False

    fh.write(f'pid={os.getpid()}\n')
    fh.flush()
    _HELD_FILES[name] = fh

    def _release():
        try:
            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
            fh.close()
        except Exception:
            pass

    atexit.register(_release)
    logger.info('cron leader acquired for %s (pid=%s)', name, os.getpid())
    return True


def _advisory_key(name: str) -> int:
    digest = hashlib.sha256(f'coremega-cron:{name}'.encode()).digest()
    return int.from_bytes(digest[:8], 'big') % (2**63 - 1)


@contextmanager
def try_cron_tick_lock(name: str, ttl_seconds: int = 3600) -> Iterator[bool]:
    """
    Yield True if this process should run the tick, else False.

    Prefer Postgres session advisory lock; fall back to Django cache.add.
    """
    from django.conf import settings
    from django.db import connection

    ttl = max(30, int(ttl_seconds))
    acquired = False
    used_pg = False
    lock_id = _advisory_key(name)

    try:
        if connection.vendor == 'postgresql':
            with connection.cursor() as cursor:
                cursor.execute('SELECT pg_try_advisory_lock(%s)', [lock_id])
                acquired = bool(cursor.fetchone()[0])
                used_pg = acquired
        else:
            from django.core.cache import cache

            acquired = bool(cache.add(f'cron-tick:{name}', str(os.getpid()), timeout=ttl))
    except Exception as exc:
        logger.warning('cron tick lock error for %s: %s — allowing run', name, exc)
        acquired = True

    try:
        yield acquired
    finally:
        if used_pg:
            try:
                with connection.cursor() as cursor:
                    cursor.execute('SELECT pg_advisory_unlock(%s)', [lock_id])
            except Exception:
                pass
        elif acquired and connection.vendor != 'postgresql':
            try:
                from django.core.cache import cache

                cache.delete(f'cron-tick:{name}')
            except Exception:
                pass


def capture_cron_exception(exc: BaseException, *, where: str) -> None:
    logger.exception('cron error in %s: %s', where, exc)
    try:
        import sentry_sdk

        sentry_sdk.capture_exception(exc)
    except Exception:
        pass
