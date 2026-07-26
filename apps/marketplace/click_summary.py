"""Shared outbound-click summary for admin + partner panels."""
from __future__ import annotations

from datetime import timedelta

from django.db.models import Count, Q
from django.utils import timezone

from apps.marketplace.models import OutboundClick, Store


def _serialize_click(click: OutboundClick) -> dict:
    return {
        'id': click.id,
        'token': str(click.token) if click.token else '',
        'username': click.username
        or (click.user.username if click.user_id else ''),
        'phone': click.phone,
        'store_id': click.store_id,
        'store_name': click.store.name_fa or click.store.name,
        'game_id': click.game_id or '',
        'game_title': (
            (click.game.title_fa or click.game.title) if click.game_id else ''
        ),
        'source': click.source,
        'status': click.status,
        'conversion_event': click.conversion_event,
        'landed_at': click.landed_at.isoformat() if click.landed_at else None,
        'converted_at': (
            click.converted_at.isoformat() if click.converted_at else None
        ),
        'created_at': click.created_at.isoformat(),
        'is_guest': not bool(click.user_id or click.username or click.phone),
    }


def build_outbound_click_summary(
    *,
    days: int = 7,
    limit: int = 50,
    store: Store | None = None,
) -> dict:
    days = max(1, min(90, int(days or 7)))
    recent_limit = max(1, min(200, int(limit or 50)))
    since = timezone.now() - timedelta(days=days)

    base = OutboundClick.objects.filter(
        created_at__gte=since,
        status__in=OutboundClick.counted_statuses(),
    )
    if store is not None:
        base = base.filter(store=store)

    qs = (
        base.values('store_id', 'store__name_fa', 'store__name')
        .annotate(clicks=Count('id'))
        .order_by('-clicks')
    )
    by_store = [
        {
            'store_id': row['store_id'],
            'store_name': row['store__name_fa'] or row['store__name'],
            'clicks': row['clicks'],
        }
        for row in qs
    ]
    total = sum(r['clicks'] for r in by_store)
    attributed = base.filter(
        Q(user__isnull=False) | ~Q(username='') | ~Q(phone='')
    ).count()
    converted = base.filter(status=OutboundClick.STATUS_CONVERTED).count()

    sponsor_qs = base.filter(source=OutboundClick.SOURCE_SPONSOR_HOME)
    sponsor_total = sponsor_qs.count()
    sponsor_by_store = [
        {
            'store_id': row['store_id'],
            'store_name': row['store__name_fa'] or row['store__name'],
            'clicks': row['clicks'],
        }
        for row in (
            sponsor_qs.values('store_id', 'store__name_fa', 'store__name')
            .annotate(clicks=Count('id'))
            .order_by('-clicks')
        )
    ]

    related = ('store', 'game', 'user')
    recent = [
        _serialize_click(c)
        for c in base.select_related(*related).order_by('-created_at')[:recent_limit]
    ]
    attributed_qs = base.filter(
        Q(user__isnull=False) | ~Q(username='') | ~Q(phone='')
    )
    recent_attributed = [
        _serialize_click(c)
        for c in attributed_qs.select_related(*related).order_by('-created_at')[
            :recent_limit
        ]
    ]
    recent_sponsor = [
        _serialize_click(c)
        for c in sponsor_qs.select_related(*related).order_by('-created_at')[
            :recent_limit
        ]
    ]

    payload = {
        'days': days,
        'total': total,
        'attributed': attributed,
        'converted': converted,
        'by_store': by_store,
        'sponsor_home': {
            'total': sponsor_total,
            'by_store': sponsor_by_store,
            'recent': recent_sponsor,
        },
        'recent': recent,
        'recent_attributed': recent_attributed,
    }
    if store is not None:
        payload['store'] = {
            'id': store.id,
            'name': store.name,
            'name_fa': store.name_fa,
            'store_kind': store.store_kind,
        }
    return payload
