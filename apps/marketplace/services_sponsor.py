"""Sponsor banner helpers: live filtering + partner request approval."""
from __future__ import annotations

from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from apps.marketplace.models import PartnerAdRequest, SponsorAd


def expire_stale_sponsor_ads() -> int:
    """Deactivate ads past expires_at; mark linked partner requests expired."""
    now = timezone.now()
    stale_ids = list(
        SponsorAd.objects.filter(is_active=True, expires_at__isnull=False, expires_at__lte=now)
        .values_list('id', flat=True)
    )
    if not stale_ids:
        return 0
    SponsorAd.objects.filter(id__in=stale_ids).update(is_active=False)
    PartnerAdRequest.objects.filter(
        sponsor_ad_id__in=stale_ids,
        status=PartnerAdRequest.STATUS_APPROVED,
    ).update(status=PartnerAdRequest.STATUS_EXPIRED)
    return len(stale_ids)


def live_sponsor_ads_qs():
    """Active, non-expired sponsor ads for the public homepage carousel."""
    from django.db.models import Q

    expire_stale_sponsor_ads()
    now = timezone.now()
    return (
        SponsorAd.objects.filter(is_active=True)
        .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
        .select_related('store')
        .order_by('sort_order', 'id')
    )


def serialize_partner_ad_request(req: PartnerAdRequest) -> dict:
    return {
        'id': req.id,
        'title': req.title,
        'banner': req.banner,
        'link_url': req.link_url,
        'duration': req.duration,
        'duration_label': req.get_duration_display(),
        'duration_days': req.duration_days,
        'status': req.status,
        'status_label': req.get_status_display(),
        'admin_note': req.admin_note or '',
        'store': req.store_id,
        'store_name': req.store.name if req.store_id else '',
        'store_name_fa': req.store.name_fa if req.store_id else '',
        'sponsor_ad_id': req.sponsor_ad_id or '',
        'approved_at': req.approved_at.isoformat() if req.approved_at else None,
        'expires_at': req.expires_at.isoformat() if req.expires_at else None,
        'created_at': req.created_at.isoformat() if req.created_at else None,
        'updated_at': req.updated_at.isoformat() if req.updated_at else None,
    }


@transaction.atomic
def approve_partner_ad_request(req: PartnerAdRequest, *, reviewer) -> PartnerAdRequest:
    if req.status != PartnerAdRequest.STATUS_PENDING:
        raise ValueError('فقط درخواست‌های در انتظار قابل تایید هستند.')
    if not (req.banner or '').strip():
        raise ValueError('تصویر بنر موجود نیست.')
    if not (req.link_url or '').strip():
        raise ValueError('لینک بنر موجود نیست.')

    now = timezone.now()
    days = req.duration_days
    expires = now + timedelta(days=days)
    ad_id = f'partner-req-{req.id}'
    store = req.store

    ad, _created = SponsorAd.objects.update_or_create(
        id=ad_id,
        defaults={
            'store': store,
            'banner': req.banner,
            'title': req.title,
            'title_fa': req.title,
            'link_url': req.link_url,
            'label': 'اسپانسر',
            'contract_date': now.date(),
            'duration_days': days,
            'expires_at': expires,
            'is_active': True,
            'sort_order': 0,
        },
    )
    req.status = PartnerAdRequest.STATUS_APPROVED
    req.approved_at = now
    req.expires_at = expires
    req.sponsor_ad = ad
    req.reviewed_by = reviewer
    req.admin_note = ''
    req.save(
        update_fields=[
            'status',
            'approved_at',
            'expires_at',
            'sponsor_ad',
            'reviewed_by',
            'admin_note',
            'updated_at',
        ]
    )
    return req


@transaction.atomic
def reject_partner_ad_request(
    req: PartnerAdRequest, *, reviewer, note: str = ''
) -> PartnerAdRequest:
    if req.status != PartnerAdRequest.STATUS_PENDING:
        raise ValueError('فقط درخواست‌های در انتظار قابل رد هستند.')
    req.status = PartnerAdRequest.STATUS_REJECTED
    req.reviewed_by = reviewer
    req.admin_note = (note or '').strip()[:2000]
    req.save(update_fields=['status', 'reviewed_by', 'admin_note', 'updated_at'])
    return req


@transaction.atomic
def remove_partner_ad_request(req: PartnerAdRequest, *, reviewer=None) -> PartnerAdRequest:
    """Admin early removal before natural expiry."""
    if req.sponsor_ad_id:
        SponsorAd.objects.filter(id=req.sponsor_ad_id).update(is_active=False)
    if req.status == PartnerAdRequest.STATUS_APPROVED:
        req.status = PartnerAdRequest.STATUS_REMOVED
        if reviewer is not None:
            req.reviewed_by = reviewer
        req.save(update_fields=['status', 'reviewed_by', 'updated_at'])
    return req
