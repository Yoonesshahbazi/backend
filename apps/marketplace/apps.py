from django.apps import AppConfig


class MarketplaceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.marketplace'
    label = 'marketplace'
    verbose_name = 'Marketplace'

    def ready(self):
        """Optional in-process offer sync cron (OFFERS_CRON_INLINE=1).

        Rolling model: each tick syncs ONE store (oldest last_crawl_at).
        Discovery runs on a separate longer interval (OFFERS_DISCOVERY_HOURS).

        Only one gunicorn worker starts the thread (flock leader election).

        Also optional Telegram channel crawl (TELEGRAM_CRAWL_INLINE=1).
        """
        import os
        import threading

        if os.environ.get('RUN_MAIN') == 'false':
            return

        self._maybe_start_telegram_crawl_cron()

        cron_on = os.environ.get('OFFERS_CRON_INLINE', '').strip() in (
            '1',
            'true',
            'True',
        )
        if not cron_on:
            return
        if getattr(self, '_offers_cron_started', False):
            return

        from apps.common.cron_lock import become_inline_cron_leader

        if not become_inline_cron_leader('offers-inline'):
            return
        self._offers_cron_started = True

        def _cron_persist(job_id: int, payload: dict) -> None:
            from django.db import close_old_connections

            close_old_connections()
            from apps.marketplace.models import SyncJob

            j = SyncJob.objects.filter(pk=job_id).first()
            if not j:
                return
            if j.status in (SyncJob.STATUS_FAILED, SyncJob.STATUS_COMPLETED):
                return
            if 'total_games' in payload:
                j.total_games = int(payload.get('total_games') or 0)
            if 'done_games' in payload:
                j.done_games = int(payload.get('done_games') or 0)
            if 'current_game' in payload:
                j.current_game = str(payload.get('current_game') or '')[:255]
            params = dict(j.params or {})
            params['progress'] = {
                'phase': payload.get('phase'),
                'progress_pct': payload.get('progress_pct'),
                'eta_seconds': payload.get('eta_seconds'),
                'discover_index': payload.get('discover_index'),
                'discover_total': payload.get('discover_total'),
            }
            j.params = params
            j.save(
                update_fields=[
                    'total_games',
                    'done_games',
                    'current_game',
                    'params',
                    'updated_at',
                ]
            )

        def run_tick(interval_sec, discovery_hours, skip_fresh):
            from datetime import timedelta

            from django.db import close_old_connections
            from django.utils import timezone

            from apps.marketplace.models import SyncJob, SyncMeta
            from apps.marketplace.scraper.progress_io import (
                LogBatcher,
                ProgressThrottler,
            )
            from apps.marketplace.services_sync import (
                KIND_OFFERS,
                next_store_for_cron,
                reap_stale_offer_jobs,
                run_discovery_only,
                run_sync_store_offers,
            )

            close_old_connections()
            # Dead workers leave jobs "running" forever; reap before the gate.
            reaped = reap_stale_offer_jobs()
            if reaped:
                print(
                    f'[offers-cron] reaped {reaped} stale offer SyncJob(s)',
                    flush=True,
                )
            if SyncJob.objects.filter(
                kind=KIND_OFFERS,
                status__in=(SyncJob.STATUS_PENDING, SyncJob.STATUS_RUNNING),
            ).exists():
                return

            disc_meta, _ = SyncMeta.objects.get_or_create(
                key='discovery',
                defaults={'offer_count': 0, 'note': ''},
            )
            disc_due = not disc_meta.synced_at or disc_meta.synced_at < (
                timezone.now() - timedelta(hours=discovery_hours)
            )
            if disc_due:
                job = SyncJob.objects.create(
                    kind='offers',
                    status=SyncJob.STATUS_RUNNING,
                    started_at=timezone.now(),
                    params={
                        'source': 'cron',
                        'mode': 'discovery',
                        'discovery_hours': discovery_hours,
                    },
                )

                def flush_log(chunk: str, _job_id=job.id):
                    print(f'[offers-cron] {chunk}', flush=True)
                    try:
                        close_old_connections()
                        j = SyncJob.objects.filter(pk=_job_id).first()
                        if j:
                            j.append_log(chunk)
                            j.save(update_fields=['log_tail', 'updated_at'])
                    except Exception:
                        pass

                log_batch = LogBatcher(flush_log)
                on_progress = ProgressThrottler(
                    lambda payload, _job_id=job.id: _cron_persist(_job_id, payload)
                )
                try:
                    summary = run_discovery_only(log=log_batch, progress=on_progress)
                    log_batch.close()
                    close_old_connections()
                    job.status = SyncJob.STATUS_COMPLETED
                    job.finished_at = timezone.now()
                    job.summary = summary
                    job.current_game = ''
                    job.save(
                        update_fields=[
                            'status',
                            'finished_at',
                            'summary',
                            'current_game',
                            'updated_at',
                        ]
                    )
                    print(f'[offers-cron] discovery done: {summary}', flush=True)
                except Exception as exc:
                    log_batch.close()
                    close_old_connections()
                    job.status = SyncJob.STATUS_FAILED
                    job.finished_at = timezone.now()
                    job.error = str(exc)[:2000]
                    job.save(
                        update_fields=['status', 'finished_at', 'error', 'updated_at']
                    )
                    print(f'[offers-cron] discovery error: {exc}', flush=True)
                return

            store = next_store_for_cron()
            if not store:
                return

            job = SyncJob.objects.create(
                kind='offers',
                status=SyncJob.STATUS_RUNNING,
                started_at=timezone.now(),
                params={
                    'source': 'cron',
                    'mode': 'store_rotate',
                    'store_id': store.id,
                    'skip_fresh_hours': skip_fresh,
                    'interval_sec': interval_sec,
                },
            )

            def flush_log(chunk: str, _job_id=job.id):
                print(f'[offers-cron] {chunk}', flush=True)
                try:
                    close_old_connections()
                    j = SyncJob.objects.filter(pk=_job_id).first()
                    if j:
                        j.append_log(chunk)
                        j.save(update_fields=['log_tail', 'updated_at'])
                except Exception:
                    pass

            log_batch = LogBatcher(flush_log)
            on_progress = ProgressThrottler(
                lambda payload, _job_id=job.id: _cron_persist(_job_id, payload)
            )

            def cancel_check(_id=job.id):
                close_old_connections()
                st = (
                    SyncJob.objects.filter(pk=_id)
                    .values_list('status', flat=True)
                    .first()
                )
                return st == SyncJob.STATUS_FAILED

            try:
                summary = run_sync_store_offers(
                    store_id=store.id,
                    discover=False,
                    skip_fresh_hours=skip_fresh,
                    log=log_batch,
                    progress=on_progress,
                    cancel_check=cancel_check,
                )
                log_batch.close()
                close_old_connections()
                job.refresh_from_db()
                if job.status == SyncJob.STATUS_FAILED:
                    return
                job.status = SyncJob.STATUS_COMPLETED
                job.finished_at = timezone.now()
                job.summary = summary
                job.done_games = job.total_games or job.done_games
                job.current_game = ''
                job.save(
                    update_fields=[
                        'status',
                        'finished_at',
                        'summary',
                        'done_games',
                        'current_game',
                        'updated_at',
                    ]
                )
                print(f'[offers-cron] store={store.id} done: {summary}', flush=True)
            except Exception as exc:
                log_batch.close()
                close_old_connections()
                job.refresh_from_db()
                if job.status == SyncJob.STATUS_FAILED:
                    print(f'[offers-cron] store={store.id} cancelled', flush=True)
                    return
                job.status = SyncJob.STATUS_FAILED
                job.finished_at = timezone.now()
                job.error = str(exc)[:2000]
                job.save(
                    update_fields=['status', 'finished_at', 'error', 'updated_at']
                )
                print(f'[offers-cron] store error: {exc}', flush=True)

        def loop():
            import time

            from django.db import close_old_connections

            from apps.common.cron_lock import (
                capture_cron_exception,
                try_cron_tick_lock,
            )

            time.sleep(180)
            minutes = os.environ.get('OFFERS_CRON_MINUTES', '').strip()
            if minutes:
                interval_sec = max(5, min(int(minutes), 180)) * 60
            else:
                hours = int(os.environ.get('OFFERS_CRON_HOURS', '6') or '6')
                interval_sec = max(10, min(hours, 48)) * 60
                if hours >= 2:
                    interval_sec = 20 * 60

            discovery_hours = int(
                os.environ.get('OFFERS_DISCOVERY_HOURS', '24') or '24'
            )
            discovery_hours = max(6, min(discovery_hours, 168))
            skip_fresh = float(os.environ.get('OFFERS_SKIP_FRESH_HOURS', '3') or '3')
            skip_fresh = max(0.0, min(skip_fresh, 48.0))

            while True:
                try:
                    close_old_connections()
                    with try_cron_tick_lock(
                        'offers-tick', ttl_seconds=max(interval_sec, 600)
                    ) as won:
                        if won:
                            run_tick(interval_sec, discovery_hours, skip_fresh)
                except Exception as exc:
                    capture_cron_exception(exc, where='offers-cron')
                time.sleep(interval_sec)

        threading.Thread(target=loop, name='offers-cron', daemon=True).start()

    def _maybe_start_telegram_crawl_cron(self):
        import os
        import threading

        tg_on = os.environ.get('TELEGRAM_CRAWL_INLINE', '').strip() in (
            '1',
            'true',
            'True',
        )
        if not tg_on or getattr(self, '_telegram_crawl_cron_started', False):
            return

        from apps.common.cron_lock import become_inline_cron_leader

        if not become_inline_cron_leader('telegram-crawl-inline'):
            return
        self._telegram_crawl_cron_started = True

        def loop():
            import time

            from django.db import close_old_connections

            from apps.common.cron_lock import (
                capture_cron_exception,
                try_cron_tick_lock,
            )

            # Delay startup so migrations/DB are ready
            time.sleep(240)
            hours = int(os.environ.get('TELEGRAM_CRAWL_HOURS', '6') or '6')
            hours = max(1, min(hours, 48))
            interval_sec = hours * 3600
            max_pages = int(os.environ.get('TELEGRAM_CRAWL_MAX_PAGES', '3') or '3')
            max_pages = max(1, min(max_pages, 10))

            while True:
                try:
                    close_old_connections()
                    with try_cron_tick_lock(
                        'telegram-crawl-tick', ttl_seconds=max(interval_sec, 600)
                    ) as won:
                        if won:
                            from apps.marketplace.telegram_crawl.sync import (
                                crawl_all_channels,
                            )

                            summary = crawl_all_channels(
                                max_pages=max_pages, only_enabled=True
                            )
                            print(
                                f'[telegram-crawl] done: channels={summary.get("channels")} '
                                f'games={summary.get("games")}',
                                flush=True,
                            )
                except Exception as exc:
                    capture_cron_exception(exc, where='telegram-crawl')
                time.sleep(interval_sec)

        threading.Thread(
            target=loop, name='telegram-crawl-cron', daemon=True
        ).start()
