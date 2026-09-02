"""Shared sync entrypoint used by management command and admin API."""
from __future__ import annotations

import threading
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import timedelta
from typing import Callable

from django.db import close_old_connections, connection, models, transaction
from django.db.models import Exists, OuterRef
from django.utils import timezone

from apps.catalog.models import Game
from apps.marketplace.models import Capacity, Offer, Store, StoreGame, SyncJob, SyncMeta
from apps.marketplace.scraper.discovery import discover_new_games
from apps.marketplace.scraper.runner import clean_offers, resolve_offers_for_game
from apps.marketplace.scraper.store_config import clear_store_config_cache, load_store_configs

# If a worker dies mid-crawl, job stays "running" forever without reaping.
STALE_OFFER_JOB_MINUTES = 25

KIND_OFFERS = 'offers'
KIND_OFFERS_STORE = 'offers-store'
OFFER_SYNC_KINDS = (KIND_OFFERS, KIND_OFFERS_STORE)
_ACTIVE_SYNC = (SyncJob.STATUS_PENDING, SyncJob.STATUS_RUNNING)


class SyncCancelled(Exception):
    """Admin stopped an in-flight offer crawl."""


def reap_stale_offer_jobs(stale_minutes: int = STALE_OFFER_JOB_MINUTES) -> int:
    """Mark offer SyncJobs stuck in pending/running as failed. Returns count."""
    cutoff = timezone.now() - timedelta(minutes=int(stale_minutes or STALE_OFFER_JOB_MINUTES))
    stale = SyncJob.objects.filter(
        kind__in=OFFER_SYNC_KINDS,
        status__in=_ACTIVE_SYNC,
        updated_at__lt=cutoff,
    )
    n = 0
    for job in stale:
        job.status = SyncJob.STATUS_FAILED
        job.finished_at = timezone.now()
        job.error = (
            f'جاب پس از {stale_minutes} دقیقه بدون پیشرفت متوقف شد '
            '(احتمالاً ری‌استارت سرور). دوباره «بروزرسانی همه» را بزنید.'
        )
        job.current_game = ''
        job.save(
            update_fields=[
                'status',
                'finished_at',
                'error',
                'current_game',
                'updated_at',
            ]
        )
        n += 1
    return n


def stop_active_offer_jobs(
    reason: str = 'توسط ادمین متوقف و جاب جدید شروع شد.',
) -> int:
    """Fail every in-flight offers / offers-store job so a new crawl can replace them."""
    n = 0
    now = timezone.now()
    for job in SyncJob.objects.filter(
        kind__in=OFFER_SYNC_KINDS,
        status__in=_ACTIVE_SYNC,
    ):
        job.status = SyncJob.STATUS_FAILED
        job.finished_at = now
        job.error = reason
        job.save(
            update_fields=['status', 'finished_at', 'error', 'updated_at']
        )
        n += 1
    return n


def stop_offer_job(
    job_id,
    reason: str = 'کراول توسط ادمین متوقف شد.',
):
    """Mark one in-flight offers job failed so the worker can exit."""
    try:
        pk = int(job_id)
    except (TypeError, ValueError):
        return None
    job = SyncJob.objects.filter(pk=pk, kind__in=OFFER_SYNC_KINDS).first()
    if not job:
        return None
    if job.status in _ACTIVE_SYNC:
        job.status = SyncJob.STATUS_FAILED
        job.finished_at = timezone.now()
        job.error = reason
        job.save(update_fields=['status', 'finished_at', 'error', 'updated_at'])
    return job


def _upsert_game_offers(
    *,
    game_id: str,
    definitive_store_ids: list[str],
    offers: list[dict],
    capacity_ids: set[int],
    now,
) -> tuple[int, int, int]:
    """Persist offers for one game. Returns (upserted, marked_oos, skipped_cap).

    Missing capacities on definitive stores are marked in_stock=False (not deleted),
    so a flaky crawl does not erase history / URLs.
    """
    upserted = 0
    skipped_cap = 0
    kept_keys: set[tuple[str, str, int]] = set()

    with transaction.atomic():
        for row in offers:
            cap = int(row['capacity'])
            if cap not in capacity_ids:
                skipped_cap += 1
                continue
            key = (row['game_id'], row['store_id'], cap)
            kept_keys.add(key)
            store_game, _ = StoreGame.objects.get_or_create(
                store_id=row['store_id'],
                game_id=row['game_id'],
                defaults={'is_active': True},
            )
            if not store_game.is_active:
                store_game.is_active = True
                store_game.save(update_fields=['is_active', 'updated_at'])
            Offer.objects.update_or_create(
                store_game=store_game,
                capacity_id=cap,
                defaults={
                    'game_id': row['game_id'],
                    'store_id': row['store_id'],
                    'price': int(row['price']),
                    'in_stock': True,
                    'product_url': row.get('product_url') or '',
                    'product_title': row.get('product_title') or '',
                    'synced_at': now,
                },
            )
            upserted += 1

        marked_oos = 0
        if definitive_store_ids:
            qs = Offer.objects.filter(
                game_id=game_id, store_id__in=definitive_store_ids
            )
            for offer in qs:
                key = (offer.game_id, offer.store_id, offer.capacity_id)
                if key not in kept_keys and offer.in_stock:
                    offer.in_stock = False
                    offer.synced_at = now
                    offer.save(update_fields=['in_stock', 'synced_at', 'updated_at'])
                    marked_oos += 1

    return upserted, marked_oos, skipped_cap


def crawlable_stores_qs(store_id: str | None = None):
    """
    Stores eligible for crawl/cron/admin sync.

    Hard rule: store_kind=online only. Physical sellers update price/stock
    themselves via the partner panel (Excel) — never via the crawler.
    """
    qs = Store.objects.filter(
        is_active=True,
        crawler_enabled=True,
        store_kind=Store.KIND_ONLINE,
    ).order_by('id')
    if store_id:
        store = Store.objects.filter(id=store_id).first()
        if store and store.store_kind == Store.KIND_PHYSICAL:
            raise ValueError(
                'فروشگاه حضوری وارد سیستم کراول نمی‌شود. '
                'به‌روزرسانی قیمت، موجودی و ظرفیت بازی‌ها فقط از پنل فروشنده '
                '(اکسل) انجام می‌شود.'
            )
        qs = Store.objects.filter(
            id=store_id,
            is_active=True,
            store_kind=Store.KIND_ONLINE,
        )
        if not qs.exists():
            raise ValueError(
                f'Store not found / inactive / not crawlable: {store_id}'
            )
    return qs


def job_store_id(job) -> str:
    return str((job.params or {}).get('store_id') or '').strip()


def active_manual_store_ids() -> set[str]:
    """Store ids with an in-flight single-store (admin button) crawl."""
    qs = SyncJob.objects.filter(kind=KIND_OFFERS_STORE, status__in=_ACTIVE_SYNC)
    return {sid for sid in (job_store_id(j) for j in qs) if sid}


def active_job_for_store(store_id: str):
    """In-flight admin single-store crawl for this shop (not cron rotation)."""
    sid = (store_id or '').strip()
    if not sid:
        return None
    for job in SyncJob.objects.filter(
        kind=KIND_OFFERS_STORE,
        status__in=_ACTIVE_SYNC,
    ).order_by('-created_at'):
        if job_store_id(job) == sid:
            return job
    return None


def next_store_for_cron() -> Store | None:
    """Oldest last_crawl_at among crawlable online stores (nulls first).

    Skips stores that already have an admin single-store crawl running so
    the global rotation does not pile onto the same shop.
    """
    qs = crawlable_stores_qs()
    busy = active_manual_store_ids()
    if busy:
        qs = qs.exclude(id__in=busy)
    return qs.order_by(
        models.F('last_crawl_at').asc(nulls_first=True),
        'id',
    ).first()


# Discovery is a smaller slice of the bar; price sync is the bulk.
_DISCOVER_WEIGHT = 0.15


def estimate_sync_progress(
    *,
    phase: str,
    discover_index: int = 0,
    discover_total: int = 0,
    done_games: int = 0,
    total_games: int = 0,
    done_stores: int = 0,
    total_stores: int = 0,
    started_at=None,
    has_discover: bool = True,
) -> dict:
    """Weighted % + ETA for admin progress bar."""
    weight = _DISCOVER_WEIGHT if has_discover else 0.0
    if phase == 'discovering':
        frac = min(1.0, max(0.0, discover_index / max(discover_total, 1)))
        pct = 100.0 * weight * frac
    elif phase == 'queue' and total_stores:
        # Store queue: completed stores + in-flight game fraction of active store.
        game_frac = 0.0
        if total_games:
            game_frac = min(1.0, max(0.0, done_games / max(total_games, 1)))
        store_frac = min(
            1.0,
            (done_stores + game_frac) / max(total_stores, 1),
        )
        pct = 100.0 * (weight + (1.0 - weight) * store_frac)
    elif phase in ('syncing', 'running'):
        frac = min(1.0, max(0.0, done_games / max(total_games, 1)))
        pct = 100.0 * (weight + (1.0 - weight) * frac)
    elif phase == 'completed':
        pct = 100.0
    else:
        pct = 0.0

    eta_seconds = None
    if started_at and pct > 1.5:
        try:
            elapsed = max((timezone.now() - started_at).total_seconds(), 1.0)
            eta_seconds = int(elapsed * (100.0 - pct) / pct)
            eta_seconds = max(30, min(eta_seconds, 6 * 3600))
        except Exception:
            eta_seconds = None

    return {
        'progress_pct': round(pct, 1),
        'eta_seconds': eta_seconds,
        'phase': phase,
    }


def _update_store_health(
    *,
    store_ids: list[str],
    no_adapter: list[str],
    per_store_hits: dict[str, int],
    per_store_definitive: dict[str, int],
    per_store_errors: dict[str, int],
    now,
) -> None:
    for sid in no_adapter:
        Store.objects.filter(id=sid).update(
            last_crawl_status=Store.CRAWL_NO_ADAPTER,
            last_crawl_note='آداپتر/endpoint کراول تعریف نشده',
            last_crawl_at=now,
        )
    for sid in store_ids:
        if sid in no_adapter:
            continue
        hits = per_store_hits.get(sid, 0)
        definitive = per_store_definitive.get(sid, 0)
        errors = per_store_errors.get(sid, 0)
        if errors and not hits and not definitive:
            status = Store.CRAWL_ERROR
            note = f'خطا در اسکرپ ({errors})'
        elif hits > 0:
            status = Store.CRAWL_OK
            note = f'{hits} پیشنهاد هم‌خوان'
        elif definitive > 0:
            status = Store.CRAWL_EMPTY
            note = 'جستجو انجام شد؛ پیشنهاد هم‌خوان یافت نشد'
        else:
            status = Store.CRAWL_EMPTY
            note = 'نتیجه قطعی ثبت نشد'
        Store.objects.filter(id=sid).update(
            last_crawl_status=status,
            last_crawl_note=note[:255],
            last_crawl_at=now,
            last_synced_at=now,
        )


def _collapse_duplicate_games(emit) -> list[dict]:
    """Same folded title (Yōtei/Yotei) must not stay as two catalog rows."""
    from apps.catalog.services_dedupe import merge_duplicate_catalog_games

    merged = merge_duplicate_catalog_games(apply=True)
    if merged:
        emit(f'Merged {len(merged)} duplicate catalog game(s)')
        for row in merged:
            emit(f'  · {row.get("removed")} → {row.get("keeper")}')
    return merged


def run_discovery_only(
    *,
    store_id: str | None = None,
    log=None,
    progress: Callable[[dict], None] | None = None,
    max_new: int = 40,
) -> dict:
    """Discover new catalog games without price sync."""
    emit = log or (lambda msg: None)
    stores = crawlable_stores_qs(store_id)
    store_ids = list(stores.values_list('id', flat=True))
    if not store_ids:
        raise ValueError('No crawlable online stores in queue.')
    configs = load_store_configs(store_ids)
    crawl_ids = list(configs.keys())
    if not crawl_ids:
        clear_store_config_cache()
        raise ValueError('هیچ فروشگاهی با endpoint کراول یافت نشد.')

    _collapse_duplicate_games(emit)

    started_at = timezone.now()

    def on_discover_progress(payload: dict):
        if not progress:
            return
        idx = int(payload.get('discover_index') or 0)
        total = int(payload.get('discover_total') or len(crawl_ids))
        sid = payload.get('store_id') or ''
        est = estimate_sync_progress(
            phase='discovering',
            discover_index=idx,
            discover_total=total,
            started_at=started_at,
            has_discover=True,
        )
        progress(
            {
                'status': 'running',
                'phase': 'discovering',
                'total_games': 0,
                'done_games': 0,
                'discover_index': idx,
                'discover_total': total,
                'current_game': (
                    f'کشف بازی‌ها — فروشگاه {idx}/{total}'
                    + (f' ({sid})' if sid else '')
                ),
                **est,
            }
        )

    new_games = discover_new_games(
        store_ids=crawl_ids,
        log=emit,
        progress=on_discover_progress,
        max_new=max_new,
    )
    now = timezone.now()
    SyncMeta.objects.update_or_create(
        key='discovery',
        defaults={
            'synced_at': now,
            'offer_count': len(new_games),
            'note': f'discovered={len(new_games)} stores={len(crawl_ids)}',
        },
    )
    summary = {
        'discovered': len(new_games),
        'game_ids': [g.id for g in new_games],
        'stores': crawl_ids,
        'synced_at': now.isoformat(),
    }
    if progress:
        progress(
            {
                'status': 'completed',
                'phase': 'completed',
                'progress_pct': 100,
                'eta_seconds': 0,
                'summary': summary,
                'current_game': '',
            }
        )
    clear_store_config_cache()
    return summary


def run_sync_store_offers(
    *,
    game_id: str | None = None,
    store_id: str | None = None,
    dry_run: bool = False,
    discover: bool = False,
    missing_only: bool = False,
    skip_fresh_hours: float = 0,
    log=None,
    progress: Callable[[dict], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> dict:
    """
    Sync prices for games × stores.

    discover defaults False — run discovery separately via run_discovery_only.
    skip_fresh_hours: skip game×store pairs synced recently (cron-friendly).
    """
    emit = log or (lambda msg: None)

    stores = crawlable_stores_qs(store_id)
    store_ids = list(stores.values_list('id', flat=True))
    if not store_ids:
        raise ValueError('No crawlable online stores in queue.')

    configs = load_store_configs(store_ids)
    crawl_ids = list(configs.keys())
    no_adapter = [sid for sid in store_ids if sid not in configs]
    if no_adapter:
        emit(f'Stores without adapter config skipped: {", ".join(no_adapter)}')
        if not dry_run:
            now_na = timezone.now()
            Store.objects.filter(id__in=no_adapter).update(
                last_crawl_status=Store.CRAWL_NO_ADAPTER,
                last_crawl_note='آداپتر/endpoint کراول تعریف نشده',
                last_crawl_at=now_na,
            )
    if not crawl_ids:
        clear_store_config_cache()
        raise ValueError(
            'هیچ فروشگاهی با endpoint کراول (DB یا آداپتر) یافت نشد. '
            'api_base_url یا origin_url را در ادمین تنظیم کنید.'
        )
    store_ids = crawl_ids
    emit(f'Adapters ready: {len(store_ids)} stores')
    _collapse_duplicate_games(emit)
    if skip_fresh_hours:
        emit(f'Skip-fresh window: {skip_fresh_hours:g}h')

    started_at = timezone.now()
    has_discover = bool(discover and not game_id and not dry_run and not missing_only)
    approx_total = Game.objects.count()
    if game_id:
        approx_total = 1

    def emit_progress(**kwargs):
        if not progress:
            return
        phase = kwargs.get('phase') or 'running'
        est = estimate_sync_progress(
            phase=phase,
            discover_index=int(kwargs.get('discover_index') or 0),
            discover_total=int(kwargs.get('discover_total') or 0),
            done_games=int(kwargs.get('done_games') or 0),
            total_games=int(kwargs.get('total_games') or approx_total or 0),
            done_stores=int(kwargs.get('done_stores') or 0),
            total_stores=int(kwargs.get('total_stores') or 0),
            started_at=started_at,
            has_discover=has_discover,
        )
        progress(
            {
                'status': 'running',
                **kwargs,
                **est,
            }
        )

    emit_progress(
        phase='discovering' if has_discover else 'syncing',
        total_games=approx_total,
        done_games=0,
        discover_index=0,
        discover_total=len(store_ids) if has_discover else 0,
        current_game='آماده‌سازی…',
    )

    discovered = 0
    if has_discover:
        emit('Discovering new games…')

        def on_discover_progress(payload: dict):
            idx = int(payload.get('discover_index') or 0)
            total = int(payload.get('discover_total') or len(store_ids))
            sid = payload.get('store_id') or ''
            emit_progress(
                phase='discovering',
                total_games=approx_total,
                done_games=0,
                discover_index=idx,
                discover_total=total,
                current_game=(
                    f'کشف بازی‌ها — فروشگاه {idx}/{total}'
                    + (f' ({sid})' if sid else '')
                ),
            )

        new_games = discover_new_games(
            store_ids=store_ids,
            log=emit,
            progress=on_discover_progress,
        )
        discovered = len(new_games)
        close_old_connections()
        approx_total = max(approx_total, Game.objects.count())
        emit_progress(
            phase='syncing',
            total_games=approx_total,
            done_games=0,
            discover_index=len(store_ids),
            discover_total=len(store_ids),
            current_game=f'کشف تمام شد (+{discovered}) — شروع همگام‌سازی قیمت',
        )

    games = Game.objects.all().order_by('title')
    if game_id:
        games = games.filter(id=game_id)
        if not games.exists():
            raise ValueError(f'Game not found: {game_id}')
    elif missing_only:
        in_stock = Offer.objects.filter(game_id=OuterRef('pk'), in_stock=True)
        games = games.annotate(_has_stock=Exists(in_stock)).filter(_has_stock=False)
        emit(f'Missing-only sync: {games.count()} games without in-stock offers')

    game_list = list(games)
    total_games = len(game_list)
    emit(f'Syncing {total_games} games × {len(store_ids)} stores...')

    emit_progress(
        phase='syncing',
        total_games=total_games,
        done_games=0,
        discover_index=len(store_ids) if has_discover else 0,
        discover_total=len(store_ids) if has_discover else 0,
        current_game='شروع همگام‌سازی قیمت‌ها…',
    )

    connection.close()
    close_old_connections()
    capacity_ids = set(Capacity.objects.values_list('id', flat=True))

    upserted = 0
    marked_oos = 0
    skipped_cap = 0
    scraped = 0
    preserved = 0
    now = timezone.now()
    per_store_hits: dict[str, int] = defaultdict(int)
    per_store_definitive: dict[str, int] = defaultdict(int)
    per_store_errors: dict[str, int] = defaultdict(int)

    # Scoped single-game sync always refreshes; cron uses skip window.
    effective_skip = 0.0 if game_id else float(skip_fresh_hours or 0)

    for idx, game in enumerate(game_list, start=1):
        if cancel_check and cancel_check():
            raise SyncCancelled('کراول توسط ادمین متوقف شد.')
        emit(f'\n→ [{idx}/{total_games}] {game.id} | {game.title}')
        emit_progress(
            phase='syncing',
            total_games=total_games,
            done_games=idx - 1,
            discover_index=len(store_ids) if has_discover else 0,
            discover_total=len(store_ids) if has_discover else 0,
            current_game=f'{idx}/{total_games} — {game.id} | {game.title}',
        )
        close_old_connections()
        try:
            raw, definitive = resolve_offers_for_game(
                game,
                store_ids,
                log=emit,
                skip_fresh_hours=effective_skip,
            )
            offers = clean_offers(raw)
        except Exception as e:
            emit(f'  !! {e}')
            for sid in store_ids:
                per_store_errors[sid] += 1
            preserved += 1
            continue

        for o in offers:
            per_store_hits[str(o.get('store_id') or '')] += 1
        for sid in definitive:
            per_store_definitive[sid] += 1

        scraped += len(offers)
        if dry_run:
            emit(
                f'  dry-run: {len(offers)} offers (definitive stores={len(definitive)})'
            )
            continue

        delete_ids = sorted(definitive)
        if not offers and not delete_ids:
            emit('  keep: inconclusive scrape — previous offers preserved')
            preserved += 1
            continue

        now = timezone.now()
        try:
            u, d, s = _upsert_game_offers(
                game_id=game.id,
                definitive_store_ids=delete_ids,
                offers=offers,
                capacity_ids=capacity_ids,
                now=now,
            )
        except Exception as e:
            close_old_connections()
            emit(f'  ! persist retry after {e}')
            u, d, s = _upsert_game_offers(
                game_id=game.id,
                definitive_store_ids=delete_ids,
                offers=offers,
                capacity_ids=capacity_ids,
                now=now,
            )
        upserted += u
        marked_oos += d
        skipped_cap += s
        emit(f'  saved upserted={u} oos={d} definitive={len(delete_ids)}')

    close_old_connections()
    total = Offer.objects.filter(in_stock=True).count()
    if not dry_run:
        _update_store_health(
            store_ids=store_ids,
            no_adapter=no_adapter,
            per_store_hits=per_store_hits,
            per_store_definitive=per_store_definitive,
            per_store_errors=per_store_errors,
            now=now,
        )
        SyncMeta.objects.update_or_create(
            key='offers',
            defaults={
                'synced_at': now,
                'offer_count': total,
                'note': (
                    f'sync_store_offers discovered={discovered} '
                    f'missing_only={missing_only} preserved={preserved} '
                    f'skip_fresh={effective_skip:g}h'
                ),
            },
        )

    summary = {
        'offer_count': total if not dry_run else scraped,
        'upserted': upserted,
        'deleted': marked_oos,  # backward-compatible key (= marked out of stock)
        'marked_out_of_stock': marked_oos,
        'skipped_capacity': skipped_cap,
        'discovered': discovered,
        'preserved_games': preserved,
        'dry_run': dry_run,
        'synced_at': now.isoformat(),
        'games_synced': total_games,
        'stores': store_ids,
        'skip_fresh_hours': effective_skip,
        'store_health': {
            sid: {
                'hits': per_store_hits.get(sid, 0),
                'definitive': per_store_definitive.get(sid, 0),
                'errors': per_store_errors.get(sid, 0),
            }
            for sid in store_ids
        },
    }
    if progress:
        progress(
            {
                'status': 'completed',
                'phase': 'completed',
                'progress_pct': 100,
                'eta_seconds': 0,
                'total_games': total_games,
                'done_games': total_games,
                'current_game': '',
                'summary': summary,
            }
        )
    clear_store_config_cache()
    return summary


def run_queued_store_sync(
    *,
    missing_only: bool = False,
    discover: bool = False,
    skip_fresh_hours: float = 0,
    max_workers: int = 2,
    log=None,
    progress: Callable[[dict], None] | None = None,
    cancel_check: Callable[[], bool] | None = None,
) -> dict:
    """
    Full catalog refresh as a queue of per-store syncs (lightweight chunks).
    Parallelism is across stores only (default 2).
    """
    emit = log or (lambda msg: None)
    stores = crawlable_stores_qs()
    store_ids = list(stores.values_list('id', flat=True))
    configs = load_store_configs(store_ids)
    busy_manual = active_manual_store_ids()
    crawl_ids = [sid for sid in configs.keys() if sid not in busy_manual]
    clear_store_config_cache()
    if not crawl_ids:
        raise ValueError('هیچ فروشگاهی با endpoint کراول یافت نشد.')

    started_at = timezone.now()
    total_stores = len(crawl_ids)
    workers = max(1, min(int(max_workers or 1), 3))
    emit(f'Store queue: {total_stores} stores, workers={workers}')

    discovered = 0
    if discover:
        dsum = run_discovery_only(log=emit, progress=None)
        discovered = int(dsum.get('discovered') or 0)
        emit(f'Discovery finished (+{discovered})')

    merged = {
        'offer_count': 0,
        'upserted': 0,
        'deleted': 0,
        'marked_out_of_stock': 0,
        'skipped_capacity': 0,
        'discovered': discovered,
        'preserved_games': 0,
        'games_synced': 0,
        'stores': crawl_ids,
        'store_results': {},
        'skip_fresh_hours': float(skip_fresh_hours or 0),
        'mode': 'store_queue',
    }

    done_stores = 0
    lock_state = {'done': 0}
    state_lock = threading.Lock()

    def emit_queue_progress(sid: str, game_payload: dict | None = None):
        if not progress:
            return
        gp = game_payload or {}
        with state_lock:
            done_now = lock_state['done']
        est = estimate_sync_progress(
            phase='queue',
            done_stores=done_now,
            total_stores=total_stores,
            done_games=int(gp.get('done_games') or 0),
            total_games=int(gp.get('total_games') or 0),
            started_at=started_at,
            has_discover=False,
        )
        progress(
            {
                'status': 'running',
                'phase': 'queue',
                'done_stores': done_now,
                'total_stores': total_stores,
                'total_games': gp.get('total_games') or 0,
                'done_games': gp.get('done_games') or 0,
                'current_game': gp.get('current_game')
                or f'فروشگاه {done_now}/{total_stores}'
                + (f' — {sid}' if sid else ''),
                **est,
            }
        )

    def sync_one(sid: str) -> tuple[str, dict]:
        close_old_connections()

        def store_progress(payload: dict):
            # Reflect in-store game progress onto queue bar.
            if payload.get('status') == 'completed':
                return
            emit_queue_progress(sid, payload)

        summary = run_sync_store_offers(
            store_id=sid,
            discover=False,
            missing_only=missing_only,
            skip_fresh_hours=skip_fresh_hours,
            log=lambda m: emit(f'[{sid}] {m}'),
            progress=store_progress,
            cancel_check=cancel_check,
        )
        return sid, summary

    emit_queue_progress('')

    if workers == 1:
        for sid in crawl_ids:
            if cancel_check and cancel_check():
                raise SyncCancelled('کراول توسط ادمین متوقف شد.')
            try:
                sid, summary = sync_one(sid)
                merged['store_results'][sid] = {
                    'upserted': summary.get('upserted', 0),
                    'deleted': summary.get('deleted', 0),
                }
                merged['upserted'] += int(summary.get('upserted') or 0)
                merged['deleted'] += int(summary.get('deleted') or 0)
                merged['marked_out_of_stock'] += int(
                    summary.get('marked_out_of_stock') or 0
                )
                merged['skipped_capacity'] += int(summary.get('skipped_capacity') or 0)
                merged['preserved_games'] += int(summary.get('preserved_games') or 0)
                merged['games_synced'] += int(summary.get('games_synced') or 0)
                merged['offer_count'] = summary.get('offer_count') or merged['offer_count']
            except SyncCancelled:
                raise
            except Exception as e:
                emit(f'[{sid}] FAILED: {e}')
                merged['store_results'][sid] = {'error': str(e)[:500]}
            with state_lock:
                lock_state['done'] += 1
                done_stores = lock_state['done']
            emit_queue_progress(sid)
            close_old_connections()
    else:
        merge_lock = threading.Lock()
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(sync_one, sid): sid for sid in crawl_ids}
            for fut in as_completed(futures):
                sid = futures[fut]
                try:
                    sid, summary = fut.result()
                    with merge_lock:
                        merged['store_results'][sid] = {
                            'upserted': summary.get('upserted', 0),
                            'deleted': summary.get('deleted', 0),
                        }
                        merged['upserted'] += int(summary.get('upserted') or 0)
                        merged['deleted'] += int(summary.get('deleted') or 0)
                        merged['marked_out_of_stock'] += int(
                            summary.get('marked_out_of_stock') or 0
                        )
                        merged['skipped_capacity'] += int(
                            summary.get('skipped_capacity') or 0
                        )
                        merged['preserved_games'] += int(
                            summary.get('preserved_games') or 0
                        )
                        merged['games_synced'] += int(summary.get('games_synced') or 0)
                        merged['offer_count'] = (
                            summary.get('offer_count') or merged['offer_count']
                        )
                except SyncCancelled:
                    raise
                except Exception as e:
                    emit(f'[{sid}] FAILED: {e}')
                    with merge_lock:
                        merged['store_results'][sid] = {'error': str(e)[:500]}
                with state_lock:
                    lock_state['done'] += 1
                    done_stores = lock_state['done']
                emit_queue_progress(sid)
                close_old_connections()

    merged['synced_at'] = timezone.now().isoformat()
    merged['stores_done'] = done_stores
    if progress:
        progress(
            {
                'status': 'completed',
                'phase': 'completed',
                'progress_pct': 100,
                'eta_seconds': 0,
                'done_stores': done_stores,
                'total_stores': total_stores,
                'current_game': '',
                'summary': merged,
            }
        )
    return merged


def games_with_stock_offers():
    """Public catalog: only games that currently have at least one in-stock offer."""
    stock = Offer.objects.filter(game_id=OuterRef('pk'), in_stock=True)
    return Game.objects.annotate(has_stock=Exists(stock)).filter(has_stock=True)
