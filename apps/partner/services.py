"""Partner catalog apply + dashboard metrics."""
from __future__ import annotations

import unicodedata

from django.utils import timezone
from django.utils.text import slugify

from apps.catalog.models import Game
from apps.marketplace.models import (
    Offer,
    OutboundClick,
    PartnerCatalogImport,
    PartnershipRequest,
    Store,
    StoreGame,
)
from apps.marketplace.scraper.matching import fold_for_catalog, normalize


def get_activated_partnership(store: Store) -> PartnershipRequest | None:
    """Partnership lead that created/owns this store and is activated."""
    return (
        PartnershipRequest.objects.filter(
            created_store=store,
            status=PartnershipRequest.STATUS_ACTIVATED,
        )
        .order_by('-updated_at', '-id')
        .first()
    )


def require_activated_partnership(store: Store) -> PartnershipRequest:
    """
    Excel publish depends on an activated partnership request for this store.
    Order: approve/activate partnership → then approve Excel → live under company name.
    """
    req = get_activated_partnership(store)
    if req:
        return req
    linked = (
        PartnershipRequest.objects.filter(created_store=store)
        .order_by('-updated_at', '-id')
        .first()
    )
    if linked:
        raise ValueError(
            f'درخواست همکاری «{linked.store_name}» هنوز تایید/فعال نشده '
            f'(وضعیت فعلی: {linked.status}). '
            'ابتدا در تب درخواست‌های همکاری آن را فعال کنید؛ '
            'بعد اکسل همان فروشگاه قابل تایید و انتشار است.'
        )
    raise ValueError(
        'برای این فروشگاه درخواست همکاری تایید‌شده‌ای ثبت نشده است. '
        'انتشار اکسل فقط بعد از تایید درخواست همکاری و فعال‌سازی فروشگاه ممکن است.'
    )


def sync_store_name_from_partnership(store: Store, req: PartnershipRequest) -> None:
    """Keep public store name aligned with the approved company name."""
    name = (req.store_name or '').strip()
    if not name:
        return
    clipped = name[:128]
    updates = []
    if store.name != clipped:
        store.name = clipped
        updates.append('name')
    if (store.name_fa or '') != clipped:
        store.name_fa = clipped
        updates.append('name_fa')
    if updates:
        store.save(update_fields=updates)


def partner_panel_url(invite_token) -> str:
    from django.conf import settings

    origin = getattr(settings, 'PARTNER_ORIGIN', 'https://vendure-cormega.ir')
    return f'{origin.rstrip("/")}/login?invite={invite_token}'


def _make_game_id(title: str, console: str) -> str:
    base = slugify(unicodedata.normalize('NFKD', title))
    if not base:
        base = slugify(normalize(title).replace(' ', '-')) or 'game'
    prefix = 'xb' if console == 'xbox' else 'ps'
    gid = f'{prefix}-{base}'[:80]
    return gid


def find_or_create_game(title: str, console: str) -> Game:
    key = normalize(title)
    fold_key = fold_for_catalog(title)
    for g in Game.objects.filter(console=console)[:800]:
        if (
            normalize(g.title) == key
            or normalize(g.title_fa or '') == key
            or fold_for_catalog(g.title) == fold_key
            or fold_for_catalog(g.title_fa or '') == fold_key
        ):
            return g
    # loose contains
    for g in Game.objects.all()[:1200]:
        nt = normalize(g.title)
        gf = fold_for_catalog(g.title)
        if key and (key == nt or key in nt or nt in key or (fold_key and fold_key == gf)):
            if g.console == console or not g.console:
                return g

    gid = _make_game_id(title, console)
    hit = Game.objects.filter(pk=gid).first()
    if hit:
        return hit
    original = gid
    n = 2
    while Game.objects.filter(pk=gid).exists():
        gid = f'{original[:70]}-{n}'
        n += 1
    platforms = ['xbox'] if console == 'xbox' else ['ps5']
    from apps.catalog.services_titles import resolve_title_fa

    title_en = title[:255]
    game = Game.objects.create(
        id=gid,
        title=title_en,
        title_fa=resolve_title_fa(title_en, title_en, translate=True)[:255],
        console=console,
        platforms=platforms,
        trending=False,
        featured=False,
        legal_account=True,
        description='',
    )
    try:
        from apps.catalog.services_descriptions import ensure_game_description

        if not ensure_game_description(game):
            game.description = 'افزوده‌شده از پنل فروشنده (اکسل)'
            game.save(update_fields=['description', 'updated_at'])
    except Exception:
        game.description = 'افزوده‌شده از پنل فروشنده (اکسل)'
        game.save(update_fields=['description', 'updated_at'])
    return game


def _parse_platforms(raw, console: str) -> list[str]:
    if isinstance(raw, (list, tuple)):
        plats = [str(p).strip() for p in raw if str(p).strip()]
    else:
        plats = [
            p.strip()
            for p in str(raw or '').replace('،', ',').split(',')
            if p.strip()
        ]
    if plats:
        return plats[:8]
    return ['xbox'] if console == 'xbox' else ['ps5']


def create_partner_game_with_offers(store: Store, data: dict) -> dict:
    """
    Create or reuse a Game, attach StoreGame + capacity Offers for this partner store.
    Store is always the authenticated partner store (not client-chosen).
    """
    partnership = require_activated_partnership(store)
    if not (store.logo or '').strip():
        raise ValueError('قبل از ثبت بازی، لوگوی فروشگاه را آپلود کنید.')

    sync_store_name_from_partnership(store, partnership)

    title = (data.get('title') or '').strip()
    title_fa = (data.get('title_fa') or data.get('titleFa') or '').strip()
    if not title:
        raise ValueError('عنوان انگلیسی بازی الزامی است.')
    from apps.catalog.services_titles import has_persian_script, resolve_title_fa

    title_fa = resolve_title_fa(title, title_fa or title, translate=True)
    if not has_persian_script(title_fa):
        raise ValueError(
            'عنوان فارسی الزامی است و باید شامل حروف فارسی باشد.'
        )

    console = (data.get('console') or 'playstation').strip().lower()
    if console not in ('playstation', 'xbox'):
        console = 'playstation'

    platforms = _parse_platforms(
        data.get('platforms'),
        console,
    )

    gid = slugify(((data.get('id') or '').strip().lower()).replace('_', '-'))[:80]
    if not gid:
        gid = _make_game_id(title, console)

    release_year = data.get('release_year', data.get('releaseYear', None))
    if release_year in ('', None):
        release_year = None
    else:
        try:
            release_year = int(release_year)
        except (TypeError, ValueError) as exc:
            raise ValueError('سال انتشار نامعتبر است.') from exc

    score = data.get('score', None)
    if score in ('', None):
        score = None
    else:
        try:
            score = int(score)
        except (TypeError, ValueError) as exc:
            raise ValueError('امتیاز نامعتبر است.') from exc
        if score < 0 or score > 100:
            raise ValueError('امتیاز باید بین ۰ تا ۱۰۰ باشد.')

    cover = (data.get('cover') or '').strip()[:500]
    description = (data.get('description') or '').strip()

    created_game = False
    game = Game.objects.filter(pk=gid).first()
    if game and normalize(game.title) != normalize(title):
        # Explicit id belongs to another title — mint a fresh id.
        gid = _make_game_id(title, console)
        original = gid
        n = 2
        while Game.objects.filter(pk=gid).exists():
            gid = f'{original[:70]}-{n}'
            n += 1
        game = None
    if not game:
        key = normalize(title)
        for g in Game.objects.filter(console=console)[:800]:
            if normalize(g.title) == key or normalize(g.title_fa or '') == key:
                game = g
                break
    if not game:
        # ensure unique pk
        original = gid
        n = 2
        while Game.objects.filter(pk=gid).exists():
            gid = f'{original[:70]}-{n}'
            n += 1
        # Catalog labels (featured/trending/…) are admin-only; partners cannot set them.
        game = Game.objects.create(
            id=gid,
            title=title[:255],
            title_fa=title_fa[:255],
            console=console,
            platforms=platforms,
            release_year=release_year,
            trending=False,
            featured=False,
            popular=False,
            good_value=False,
            newest=False,
            score=score,
            legal_account=True,
            cover=cover,
            banner='',
            description=description,
        )
        created_game = True
        if not description:
            try:
                from apps.catalog.services_descriptions import ensure_game_description

                ensure_game_description(game)
                game.refresh_from_db(fields=['description'])
            except Exception:
                pass
    else:
        # refresh metadata when partner supplies values (do not wipe curated copy)
        updates = []
        if title_fa and not has_persian_script(game.title_fa or ''):
            game.title_fa = title_fa[:255]
            updates.append('title_fa')
        elif title_fa and not (game.title_fa or '').strip():
            game.title_fa = title_fa[:255]
            updates.append('title_fa')
        if cover and not (game.cover or '').strip():
            game.cover = cover
            updates.append('cover')
        if description and (
            not (game.description or '').strip()
            or (game.description or '').startswith('کشف‌شده')
            or (game.description or '').startswith('افزوده‌شده')
        ):
            game.description = description
            updates.append('description')
        if platforms and not (game.platforms or []):
            game.platforms = platforms
            updates.append('platforms')
        if release_year and not game.release_year:
            game.release_year = release_year
            updates.append('release_year')
        if updates:
            game.save(update_fields=updates + ['updated_at'])
        if not (game.description or '').strip():
            try:
                from apps.catalog.services_descriptions import ensure_game_description

                ensure_game_description(game)
                game.refresh_from_db(fields=['description'])
            except Exception:
                pass

    store_game, _ = StoreGame.objects.get_or_create(
        store=store,
        game=game,
        defaults={'is_active': True},
    )
    if not store_game.is_active:
        store_game.is_active = True
        store_game.save(update_fields=['is_active', 'updated_at'])

    raw_offers = data.get('offers') or []
    if not isinstance(raw_offers, list):
        raw_offers = []
    # Also accept flat capacity1Price style
    if not raw_offers:
        for cap in (1, 2, 3):
            price = data.get(f'capacity_{cap}_price') or data.get(
                f'capacity{cap}Price'
            )
            if price in (None, ''):
                continue
            try:
                price_i = int(price)
            except (TypeError, ValueError):
                continue
            if price_i <= 0:
                continue
            in_stock = data.get(f'capacity_{cap}_in_stock')
            if in_stock is None:
                in_stock = data.get(f'capacity{cap}InStock', True)
            raw_offers.append(
                {
                    'capacity': cap,
                    'price': price_i,
                    'in_stock': bool(in_stock),
                }
            )

    now = timezone.now()
    upserted = 0
    offer_rows = []
    for offer in raw_offers:
        try:
            cap = int(offer.get('capacity') or 0)
            price = int(offer.get('price') or 0)
        except (TypeError, ValueError):
            continue
        if cap not in (1, 2, 3) or price <= 0:
            continue
        obj, _ = Offer.objects.update_or_create(
            store_game=store_game,
            capacity_id=cap,
            defaults={
                'game_id': game.id,
                'store_id': store.id,
                'price': price,
                'in_stock': bool(offer.get('in_stock', True)),
                'product_title': (title_fa or title)[:512],
                'synced_at': now,
            },
        )
        upserted += 1
        offer_rows.append(
            {
                'id': obj.id,
                'capacity': cap,
                'price': obj.price,
                'in_stock': obj.in_stock,
            }
        )

    if upserted == 0:
        raise ValueError(
            'حداقل یک ظرفیت با قیمت معتبر (۱ تا ۳) برای اتصال به فروشگاه لازم است.'
        )

    if not store.is_active:
        store.is_active = True
        store.save(update_fields=['is_active'])

    return {
        'created_game': created_game,
        'game_id': game.id,
        'title': game.title,
        'title_fa': game.title_fa,
        'console': game.console,
        'store_id': store.id,
        'store_name': store.name_fa or store.name,
        'offers_upserted': upserted,
        'offers': offer_rows,
        'detail': (
            f'بازی به فروشگاه «{store.name_fa or store.name}» متصل شد '
            f'({upserted} ظرفیت).'
        ),
    }


def apply_catalog_import(imp: PartnerCatalogImport) -> dict:
    """Publish pending import rows onto StoreGame/Offer under the partner company name."""
    store = imp.store
    partnership = require_activated_partnership(store)
    if not (store.logo or '').strip():
        raise ValueError('لوگوی فروشگاه قبل از تایید اکسل الزامی است.')

    sync_store_name_from_partnership(store, partnership)

    now = timezone.now()
    upserted = 0
    games_touched = 0
    for row in imp.rows or []:
        title = (row.get('title') or '').strip()
        if not title:
            continue
        console = row.get('console') or 'playstation'
        if console not in ('playstation', 'xbox'):
            console = 'playstation'
        game = find_or_create_game(title, console)
        games_touched += 1
        store_game, _ = StoreGame.objects.get_or_create(
            store=store,
            game=game,
            defaults={'is_active': True},
        )
        if not store_game.is_active:
            store_game.is_active = True
            store_game.save(update_fields=['is_active', 'updated_at'])

        for offer in row.get('offers') or []:
            cap = int(offer.get('capacity') or 0)
            price = int(offer.get('price') or 0)
            if cap not in (1, 2, 3) or price <= 0:
                continue
            Offer.objects.update_or_create(
                store_game=store_game,
                capacity_id=cap,
                defaults={
                    'game_id': game.id,
                    'store_id': store.id,
                    'price': price,
                    'in_stock': bool(offer.get('in_stock', True)),
                    'product_title': title[:512],
                    'synced_at': now,
                },
            )
            upserted += 1

    if not store.is_active:
        store.is_active = True
        store.save(update_fields=['is_active'])

    company = partnership.store_name or store.name_fa or store.name
    return {
        'games': games_touched,
        'offers_upserted': upserted,
        'company_name': company,
        'partnership_id': partnership.id,
        'store_id': store.id,
        'store_kind': store.store_kind,
    }


def store_dashboard_stats(store: Store) -> dict:
    games_active = StoreGame.objects.filter(store=store, is_active=True).count()
    offers_qs = Offer.objects.filter(store=store)
    offers_total = offers_qs.count()
    offers_in_stock = offers_qs.filter(in_stock=True).count()
    capacities_active = (
        offers_qs.filter(in_stock=True).values('capacity_id').distinct().count()
    )

    clicks = OutboundClick.objects.filter(store=store)
    click_total = clicks.filter(
        status__in=OutboundClick.counted_statuses()
    ).count()
    purchases_success = clicks.filter(status=OutboundClick.STATUS_CONVERTED).count()
    purchases_pending = clicks.filter(
        status__in=(OutboundClick.STATUS_PENDING, OutboundClick.STATUS_LANDED)
    ).count()

    # Revenue: sum conversion_amount; fallback Offer.price when amount missing
    revenue = 0
    converted = clicks.filter(status=OutboundClick.STATUS_CONVERTED).select_related(
        'game', 'capacity'
    )
    for c in converted.iterator(chunk_size=200):
        if c.conversion_amount:
            revenue += int(c.conversion_amount)
            continue
        if c.game_id and c.capacity_id:
            price = (
                Offer.objects.filter(
                    store=store, game_id=c.game_id, capacity_id=c.capacity_id
                )
                .values_list('price', flat=True)
                .first()
            )
            if price:
                revenue += int(price)

    return {
        'games_active': games_active,
        'offers_total': offers_total,
        'offers_in_stock': offers_in_stock,
        'capacities_active': capacities_active,
        'clicks': click_total,
        'purchases_success': purchases_success,
        'purchases_pending': purchases_pending,
        'revenue': revenue,
        'store_kind': store.store_kind,
        'logo': store.logo or '',
        'logo_required': not bool((store.logo or '').strip()),
        'url': store.url or '',
        'telegram_url': store.telegram_url or '',
        'instagram_url': store.instagram_url or '',
        'entry_url': store.entry_url or '',
        'address': store.address or '',
        'likes_count': int(store.likes_count or 0),
    }
