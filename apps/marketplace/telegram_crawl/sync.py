"""Sync Telegram channel posts into physical Store / Game / Offer rows."""

from __future__ import annotations

import logging
import re
import unicodedata
from typing import Optional

from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.catalog.models import Game
from apps.marketplace.models import Offer, Store, StoreGame, TelegramCrawlChannel
from apps.marketplace.scraper.matching import fold_for_catalog, normalize
from apps.marketplace.telegram_crawl.fetch import fetch_recent_posts
from apps.marketplace.telegram_crawl.media import persist_remote_image
from apps.marketplace.telegram_crawl.parse import ParsedGamePost, parse_game_post

logger = logging.getLogger(__name__)

DEFAULT_CHANNELS = (
    ('gameparadise_official', 'گیم پردایس', 10),
    ('PSNSTARSS', 'PSN Stars', 20),
)


def _store_id_for_username(username: str) -> str:
    base = slugify(username) or 'telegram'
    return f'tg-{base}'[:64]


def ensure_store_for_channel(channel: TelegramCrawlChannel) -> Store:
    """Create/update linked physical store for this channel."""
    user = channel.username.strip().lstrip('@')
    sid = _store_id_for_username(user)
    title = (channel.title or user).strip()[:128]
    tg_url = f'https://t.me/{user}'

    store = channel.store
    if store is None:
        store = Store.objects.filter(pk=sid).first()
    if store is None:
        store = Store(
            id=sid,
            name=title,
            name_fa=title,
            store_kind=Store.KIND_PHYSICAL,
            crawler_enabled=False,
            is_active=True,
            telegram_url=tg_url,
            url=tg_url,
        )
        store.save()
    else:
        fields = []
        if store.store_kind != Store.KIND_PHYSICAL:
            store.store_kind = Store.KIND_PHYSICAL
            fields.append('store_kind')
        store.crawler_enabled = False
        if 'crawler_enabled' not in fields:
            fields.append('crawler_enabled')
        if not (store.telegram_url or '').strip():
            store.telegram_url = tg_url
            fields.append('telegram_url')
        if not (store.url or '').strip():
            store.url = tg_url
            fields.append('url')
        # Preserve admin-set EN/FA names; only fill blanks.
        if title and not (store.name or '').strip():
            store.name = title
            fields.append('name')
        if title and not (store.name_fa or '').strip():
            store.name_fa = title
            fields.append('name_fa')
        if fields:
            store.save(update_fields=list(dict.fromkeys(fields)))

    if channel.store_id != store.id:
        channel.store = store
        channel.save(update_fields=['store', 'updated_at'])
    return store


def ensure_default_telegram_channels() -> int:
    created = 0
    for username, title, order in DEFAULT_CHANNELS:
        obj, was = TelegramCrawlChannel.objects.get_or_create(
            username=username,
            defaults={
                'title': title,
                'enabled': True,
                'sort_order': order,
            },
        )
        if was:
            created += 1
        ensure_store_for_channel(obj)
    return created


def _make_game_id(title: str, console: str) -> str:
    base = slugify(unicodedata.normalize('NFKD', title))
    if not base:
        base = slugify(normalize(title).replace(' ', '-')) or 'game'
    prefix = 'xb' if console == 'xbox' else 'ps'
    return f'{prefix}-{base}'[:80]


def find_or_create_game(parsed: ParsedGamePost) -> tuple[Game, bool]:
    key = normalize(parsed.title)
    fold_key = fold_for_catalog(parsed.title)
    console = parsed.console if parsed.console in ('playstation', 'xbox') else 'playstation'
    for g in Game.objects.filter(console=console)[:1000]:
        if (
            normalize(g.title) == key
            or normalize(g.title_fa or '') == key
            or fold_for_catalog(g.title) == fold_key
            or fold_for_catalog(g.title_fa or '') == fold_key
        ):
            try:
                from apps.catalog.services_titles import ensure_game_title_fa

                ensure_game_title_fa(g, save=True)
            except Exception:
                pass
            return g, False

    gid = _make_game_id(parsed.title, console)
    hit = Game.objects.filter(pk=gid).first()
    if hit:
        # #region agent log
        from apps.marketplace.scraper.matching import _agent_dbg

        _agent_dbg(
            'C',
            'telegram_crawl/sync.py:find_or_create_game',
            'reused existing game by slug',
            {'parsed': parsed.title, 'key': key, 'hit': hit.id},
        )
        # #endregion
        return hit, False
    original = gid
    n = 2
    while Game.objects.filter(pk=gid).exists():
        gid = f'{original[:70]}-{n}'
        n += 1

    platforms = parsed.platforms or (['xbox'] if console == 'xbox' else ['ps5'])
    from apps.catalog.services_titles import resolve_title_fa

    title_en = parsed.title[:255]
    create_kwargs = {
        'id': gid,
        'title': title_en,
        'title_fa': resolve_title_fa(title_en, title_en, translate=True)[:255],
        'console': console,
        'platforms': platforms[:8],
        'trending': False,
        'featured': False,
        'legal_account': True,
        'description': 'افزوده‌شده از کراول کانال تلگرام',
    }
    # Optional catalog label flags (present after catalog.0002_game_label_flags)
    for flag in ('popular', 'good_value', 'newest'):
        if hasattr(Game, flag):
            create_kwargs[flag] = False
    game = Game.objects.create(**create_kwargs)
    # #region agent log
    from apps.marketplace.scraper.matching import _agent_dbg

    _agent_dbg(
        'C',
        'telegram_crawl/sync.py:find_or_create_game',
        'created NEW game row',
        {'parsed': parsed.title, 'key': key, 'new_id': game.id},
    )
    # #endregion
    return game, True


def upsert_parsed_post(store: Store, parsed: ParsedGamePost) -> dict:
    """Upsert game/offers for one parsed post. Returns change stats."""
    from apps.catalog.services_covers import (
        ensure_game_cover,
        is_good_catalog_cover,
    )

    with transaction.atomic():
        game, game_created = find_or_create_game(parsed)
        stats = {
            'touched': False,
            'game_created': game_created,
            'game_id': game.id,
            'game_title': (game.title_fa or game.title or parsed.title)[:120],
            'offers_upserted': 0,
            'offers_created': 0,
            'prices_changed': 0,
            'price_changes': [],  # [{capacity, old_price, new_price}]
            'cover_fetched': False,
        }

        # Cheap cover only inside the DB transaction (no network).
        ensure_game_cover(game, allow_remote=False)

        # Merge platforms
        plats = list(game.platforms or [])
        for p in parsed.platforms:
            if p and p not in plats:
                plats.append(p)
        if plats != list(game.platforms or []):
            game.platforms = plats[:8]
            game.save(update_fields=['platforms', 'updated_at'])

        store_game, _ = StoreGame.objects.get_or_create(
            store=store,
            game=game,
            defaults={'is_active': True},
        )
        if not store_game.is_active:
            store_game.is_active = True
            store_game.save(update_fields=['is_active'])

        now = timezone.now()
        for offer in parsed.offers:
            if offer.capacity not in (1, 2, 3):
                continue
            price = int(offer.price or 0)
            if offer.in_stock and price < 1:
                continue
            if not offer.in_stock:
                price = max(price, 1)  # PositiveIntegerField requires > 0

            existing = Offer.objects.filter(
                store_game=store_game,
                capacity_id=offer.capacity,
            ).first()
            old_price = int(existing.price) if existing else None
            created = existing is None
            price_changed = (
                existing is not None
                and bool(offer.in_stock)
                and old_price is not None
                and old_price != price
            )

            Offer.objects.update_or_create(
                store_game=store_game,
                capacity_id=offer.capacity,
                defaults={
                    'game_id': game.id,
                    'store_id': store.id,
                    'price': price,
                    'in_stock': bool(offer.in_stock),
                    'product_url': (parsed.post_url or store.telegram_url or '')[:500],
                    'product_title': parsed.title[:512],
                    'synced_at': now,
                },
            )
            stats['offers_upserted'] += 1
            if created:
                stats['offers_created'] += 1
            if price_changed:
                stats['prices_changed'] += 1
                stats['price_changes'].append(
                    {
                        'capacity': offer.capacity,
                        'old_price': old_price,
                        'new_price': price,
                        'store': store.name_fa or store.name or store.id,
                        'game_title': stats['game_title'],
                        'game_id': game.id,
                    }
                )

        stats['touched'] = stats['offers_upserted'] > 0 or game_created

    # Remote PS/Steam cover in background — never block crawl / gunicorn workers.
    if game_created or not is_good_catalog_cover(game.cover):
        from apps.catalog.cover_middleware import after_game_persisted

        stats['cover_fetched'] = bool(after_game_persisted(game.id))

    return stats


def crawl_channel(
    channel: TelegramCrawlChannel,
    *,
    max_pages: int = 3,
) -> dict:
    store = ensure_store_for_channel(channel)
    try:
        page = fetch_recent_posts(channel.username, max_pages=max_pages)
    except Exception as exc:  # noqa: BLE001
        logger.exception('telegram fetch failed @%s', channel.username)
        channel.last_crawled_at = timezone.now()
        channel.last_status = TelegramCrawlChannel.STATUS_ERROR
        channel.last_note = str(exc)[:255]
        channel.save(
            update_fields=['last_crawled_at', 'last_status', 'last_note', 'updated_at']
        )
        return {
            'username': channel.username,
            'ok': False,
            'error': str(exc),
            'posts': 0,
            'games': 0,
            'games_created': 0,
            'covers_fetched': 0,
            'prices_changed': 0,
            'offers_created': 0,
            'new_game_titles': [],
            'price_change_samples': [],
        }

    if page.title and page.title != channel.title:
        channel.title = page.title[:160]
        channel.save(update_fields=['title', 'updated_at'])
        if store.name_fa != channel.title:
            store.name = channel.title[:128]
            store.name_fa = channel.title[:128]
            store.save(update_fields=['name', 'name_fa'])

    if page.logo_url:
        logo = persist_remote_image(page.logo_url, folder='stores')
        if logo and logo != (store.logo or ''):
            store.logo = logo[:512]
            store.save(update_fields=['logo'])

    games_ok = 0
    scanned = 0
    games_created = 0
    prices_changed = 0
    offers_created = 0
    covers_fetched = 0
    new_game_titles: list[str] = []
    price_change_samples: list[dict] = []
    seen_new_ids: set[str] = set()

    for post in page.posts:
        scanned += 1
        parsed = parse_game_post(post)
        if not parsed:
            continue
        try:
            stats = upsert_parsed_post(store, parsed)
            if not stats.get('touched'):
                continue
            games_ok += 1
            if stats.get('game_created'):
                games_created += 1
                gid = str(stats.get('game_id') or '')
                if gid and gid not in seen_new_ids:
                    seen_new_ids.add(gid)
                    title = (stats.get('game_title') or '').strip()
                    if title and len(new_game_titles) < 12:
                        new_game_titles.append(title)
            if stats.get('cover_fetched'):
                covers_fetched += 1
            prices_changed += int(stats.get('prices_changed') or 0)
            offers_created += int(stats.get('offers_created') or 0)
            for change in stats.get('price_changes') or []:
                if len(price_change_samples) < 12:
                    price_change_samples.append(change)
        except Exception:  # noqa: BLE001
            logger.exception(
                'upsert failed @%s msg=%s', channel.username, post.message_id
            )

    channel.last_crawled_at = timezone.now()
    if games_ok:
        channel.last_status = TelegramCrawlChannel.STATUS_OK
        channel.last_note = (
            f'{games_ok} بازی از {scanned} پست'
            f' | جدید:{games_created} | کاور:{covers_fetched}'
            f' | تغییرقیمت:{prices_changed}'
        )[:255]
    else:
        channel.last_status = TelegramCrawlChannel.STATUS_EMPTY
        channel.last_note = f'هیچ پست بازی معتبری در {scanned} پست نبود'
    channel.save(
        update_fields=['last_crawled_at', 'last_status', 'last_note', 'updated_at']
    )
    store.last_synced_at = timezone.now()
    store.last_crawl_status = 'ok' if games_ok else 'empty'
    store.last_crawl_note = channel.last_note[:255]
    store.last_crawl_at = channel.last_crawled_at
    store.save(
        update_fields=[
            'last_synced_at',
            'last_crawl_status',
            'last_crawl_note',
            'last_crawl_at',
        ]
    )
    return {
        'username': channel.username,
        'ok': True,
        'posts': scanned,
        'games': games_ok,
        'games_created': games_created,
        'covers_fetched': covers_fetched,
        'prices_changed': prices_changed,
        'offers_created': offers_created,
        'new_game_titles': new_game_titles,
        'price_change_samples': price_change_samples,
        'status': channel.last_status,
        'note': channel.last_note,
    }


def crawl_all_channels(*, max_pages: int = 3, only_enabled: bool = True) -> dict:
    ensure_default_telegram_channels()
    qs = TelegramCrawlChannel.objects.all().order_by('sort_order', 'username')
    if only_enabled:
        qs = qs.filter(enabled=True)
    results = []
    for ch in qs:
        results.append(crawl_channel(ch, max_pages=max_pages))

    new_titles: list[str] = []
    seen_titles: set[str] = set()
    price_samples: list[dict] = []
    for row in results:
        for title in row.get('new_game_titles') or []:
            key = str(title).strip().lower()
            if not key or key in seen_titles:
                continue
            seen_titles.add(key)
            if len(new_titles) < 20:
                new_titles.append(title)
        for change in row.get('price_change_samples') or []:
            if len(price_samples) < 20:
                price_samples.append(change)

    return {
        'channels': len(results),
        'games': sum(int(r.get('games') or 0) for r in results),
        'games_created': sum(int(r.get('games_created') or 0) for r in results),
        'covers_fetched': sum(int(r.get('covers_fetched') or 0) for r in results),
        'prices_changed': sum(int(r.get('prices_changed') or 0) for r in results),
        'offers_created': sum(int(r.get('offers_created') or 0) for r in results),
        'new_game_titles': new_titles,
        'price_change_samples': price_samples,
        'results': results,
    }


def normalize_username(raw: str) -> str:
    s = (raw or '').strip()
    s = re.sub(r'^https?://t\.me/', '', s, flags=re.I)
    s = s.split('?')[0].split('/')[0]
    return s.lstrip('@').strip()
