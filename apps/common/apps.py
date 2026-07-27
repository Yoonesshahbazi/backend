from django.apps import AppConfig


class CommonConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.common'
    label = 'common'
    verbose_name = 'Common'

    def ready(self):
        # Optional in-process 5h blog cron (set BLOG_CRON_INLINE=1 on Railway).
        import os
        import threading

        if os.environ.get('RUN_MAIN') == 'false':
            return

        cron_on = os.environ.get('BLOG_CRON_INLINE', '').strip() in ('1', 'true', 'True')
        repair_on = os.environ.get('COVER_REPAIR_ON_BOOT', '').strip() in (
            '1',
            'true',
            'True',
        )
        seed_seo_on = os.environ.get('SEED_SEO_BLOG_ON_BOOT', '').strip() in (
            '1',
            'true',
            'True',
        )
        # Production blog cron host also refreshes SEO pillar posts on boot.
        if cron_on:
            seed_seo_on = True

        if not cron_on and not repair_on and not seed_seo_on:
            return
        if getattr(self, '_blog_cron_started', False):
            return

        from apps.common.cron_lock import become_inline_cron_leader

        # One leader across gunicorn workers — avoids duplicate repair/crawl.
        if not become_inline_cron_leader('common-inline'):
            return
        self._blog_cron_started = True

        def seed_seo_once():
            import time

            from apps.common.cron_lock import capture_cron_exception, try_cron_tick_lock

            time.sleep(25)
            try:
                with try_cron_tick_lock('seo-blog-seed', ttl_seconds=3600) as won:
                    if not won:
                        return
                    from apps.common.seo_blog_posts import ensure_seo_blog_posts

                    summary = ensure_seo_blog_posts()
                    print(f'seo blog seed: {summary}', flush=True)
            except Exception as exc:
                capture_cron_exception(exc, where='seo-blog-seed')

        def repair_once():
            import time
            from datetime import timedelta

            from django.utils import timezone

            from apps.common.cron_lock import capture_cron_exception, try_cron_tick_lock

            time.sleep(45)
            try:
                with try_cron_tick_lock('cover-repair-tick', ttl_seconds=3600) as won:
                    if not won:
                        return
                    from apps.catalog.models import Game
                    from apps.catalog.services_covers import (
                        repair_game_covers,
                        sanitize_game_covers,
                    )
                    from apps.common.media_service import is_durable_media
                    from apps.common.models import BlogPost
                    from apps.common.services_blog import repair_blog_covers
                    from apps.marketplace.models import SyncMeta

                    meta, _ = SyncMeta.objects.get_or_create(
                        key='cover_repair',
                        defaults={'offer_count': 0, 'note': ''},
                    )
                    durable = is_durable_media()
                    empty_covers = Game.objects.filter(cover='').exists()
                    has_promo = (
                        Game.objects.filter(cover__icontains='telesco.pe').exists()
                        or Game.objects.filter(
                            cover__icontains='/media/covers/tg-'
                        ).exists()
                    )
                    stale_ephemeral = False
                    if not durable:
                        stale_ephemeral = (
                            BlogPost.objects.filter(
                                cover_image__contains='/media/'
                            ).exists()
                            or Game.objects.filter(cover__contains='/media/').exists()
                        )
                    due = (
                        repair_on
                        or empty_covers
                        or has_promo
                        or stale_ephemeral
                        or not meta.synced_at
                        or meta.synced_at < timezone.now() - timedelta(hours=12)
                    )
                    if not due:
                        return
                    if has_promo or empty_covers:
                        san = sanitize_game_covers()
                        print(f'cover sanitize: {san}', flush=True)
                    blog = repair_blog_covers(limit=200, preserve_media=durable)
                    # Prefer static/inherit; cap remote Steam lookups to keep cron cheap.
                    games = repair_game_covers(
                        limit=400,
                        remote=True,
                        remote_limit=20,
                        empty_only=durable,
                    )
                    meta.synced_at = timezone.now()
                    note = (
                        f'blog_fixed={blog.get("fixed")}; '
                        f'g_static={games.get("fixed_static")}; '
                        f'g_inherit={games.get("fixed_inherited")}; '
                        f'g_remote={games.get("fixed_remote")}; '
                        f'cleared={games.get("cleared_promo")}; '
                        f'durable={durable}'
                    )
                    meta.note = note[:255]
                    meta.offer_count = (
                        int(blog.get('fixed') or 0)
                        + int(games.get('fixed_static') or 0)
                        + int(games.get('fixed_inherited') or 0)
                        + int(games.get('fixed_remote') or 0)
                    )
                    meta.save(update_fields=['synced_at', 'note', 'offer_count'])
                    print(f'cover repair done: {meta.note}', flush=True)
            except Exception as exc:
                capture_cron_exception(exc, where='cover-repair')

        def loop():
            import time
            from datetime import timedelta

            from django.utils import timezone

            from apps.common.cron_lock import (
                capture_cron_exception,
                try_cron_tick_lock,
            )

            time.sleep(90)
            while True:
                try:
                    with try_cron_tick_lock(
                        'blog-crawl-tick', ttl_seconds=5 * 3600
                    ) as won:
                        if won:
                            from apps.common.services_blog import (
                                crawl_trusted_sites,
                                ensure_default_trusted_sites,
                            )
                            from apps.marketplace.models import SyncMeta

                            ensure_default_trusted_sites()
                            meta, _ = SyncMeta.objects.get_or_create(
                                key='blog_crawl',
                                defaults={'offer_count': 0, 'note': ''},
                            )
                            due = not meta.synced_at or meta.synced_at < (
                                timezone.now() - timedelta(hours=5)
                            )
                            if due:
                                summary = crawl_trusted_sites(per_site=1)
                                meta.synced_at = timezone.now()
                                meta.note = f"created={summary.get('created')}"
                                meta.offer_count = int(summary.get('created') or 0)
                                meta.save(
                                    update_fields=['synced_at', 'note', 'offer_count']
                                )
                except Exception as exc:
                    capture_cron_exception(exc, where='blog-cron')
                time.sleep(5 * 3600)

        def repair_again():
            import time

            time.sleep(8 * 60)
            repair_once()

        if seed_seo_on:
            threading.Thread(target=seed_seo_once, name='seo-blog-seed', daemon=True).start()
        if repair_on or cron_on:
            threading.Thread(target=repair_once, name='cover-repair', daemon=True).start()
            threading.Thread(target=repair_again, name='cover-repair-2', daemon=True).start()
        if cron_on:
            threading.Thread(target=loop, name='blog-cron', daemon=True).start()
