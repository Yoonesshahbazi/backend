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
from apps.marketplace.scraper.matching import normalize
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
        if title and store.name_fa != title:
            store.name = title
            store.name_fa = title
            fields.extend(['name', 'name_fa'])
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


def find_or_create_game(parsed: ParsedGamePost) -> Game:
    key = normalize(parsed.title)
    console = parsed.console if parsed.console in ('playstation', 'xbox') else 'playstation'
    for g in Game.objects.filter(console=console)[:1000]:
        if normalize(g.title) == key or normalize(g.title_fa or '') == key:
            return g

    gid = _make_game_id(parsed.title, console)
    original = gid
    n = 2
    while Game.objects.filter(pk=gid).exists():
        gid = f'{original[:70]}-{n}'
        n += 1

    platforms = parsed.platforms or (['xbox'] if console == 'xbox' else ['ps5'])
    create_kwargs = {
        'id': gid,
        'title': parsed.title[:255],
        'title_fa': parsed.title[:255],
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
    return game


def _should_set_cover(game: Game) -> bool:
    cover = (game.cover or '').strip()
    if not cover:
        return True
    # Allow overwrite for covers that came from telegram/telesco CDN
    if 'telesco.pe' in cover or '/media/covers/tg-' in cover:
        return True
    return False


@transaction.atomic
def upsert_parsed_post(store: Store, parsed: ParsedGamePost) -> bool:
    game = find_or_create_game(parsed)

    if parsed.photo_url and _should_set_cover(game):
        cover = persist_remote_image(parsed.photo_url, folder='covers')
        if cover and cover != (game.cover or ''):
            game.cover = cover[:500]
            game.save(update_fields=['cover', 'updated_at'])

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
    upserted = 0
    for offer in parsed.offers:
        if offer.capacity not in (1, 2, 3):
            continue
        price = int(offer.price or 0)
        if offer.in_stock and price < 1:
            continue
        if not offer.in_stock:
            price = max(price, 1)  # PositiveIntegerField requires > 0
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
        upserted += 1
    return upserted > 0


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
    for post in page.posts:
        scanned += 1
        parsed = parse_game_post(post)
        if not parsed:
            continue
        try:
            if upsert_parsed_post(store, parsed):
                games_ok += 1
        except Exception:  # noqa: BLE001
            logger.exception(
                'upsert failed @%s msg=%s', channel.username, post.message_id
            )

    channel.last_crawled_at = timezone.now()
    if games_ok:
        channel.last_status = TelegramCrawlChannel.STATUS_OK
        channel.last_note = f'{games_ok} بازی از {scanned} پست'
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
    return {
        'channels': len(results),
        'games': sum(int(r.get('games') or 0) for r in results),
        'results': results,
    }


def normalize_username(raw: str) -> str:
    s = (raw or '').strip()
    s = re.sub(r'^https?://t\.me/', '', s, flags=re.I)
    s = s.split('?')[0].split('/')[0]
    return s.lstrip('@').strip()
