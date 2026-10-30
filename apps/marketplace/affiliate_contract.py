"""Render store affiliate agreement markdown from live Store fields."""
from __future__ import annotations

from pathlib import Path

from django.conf import settings

_TEMPLATE_CANDIDATES = (
    Path(settings.BASE_DIR).resolve().parents[1] / 'product' / 'contracts' / 'store-affiliate-agreement.md',
    Path(settings.BASE_DIR).resolve().parent.parent / 'product' / 'contracts' / 'store-affiliate-agreement.md',
)


def load_agreement_template() -> str:
    for path in _TEMPLATE_CANDIDATES:
        if path.is_file():
            return path.read_text(encoding='utf-8')
    # Fallback inline (tests / missing monorepo path)
    return (
        '# توافق‌نامه\n\n'
        'فروشگاه {{store_name_fa}} ({{store_id}})\n'
        'کد {{referral_code}} · param {{referral_param}}\n'
        'تخفیف {{user_discount_percent}}٪ · کمیسیون {{commission_percent}}٪\n'
        'hold {{hold_days}} · وضعیت {{contract_status}} · enabled {{affiliate_enabled}}\n'
        'نمایش کد {{show_code_on_site_fa}}\n'
        'تسویه: {{settlement_notes}}\n'
        'شروع {{contract_start_date}} · پرداخت {{payment_days}} · فسخ {{terminate_days}}\n'
    )


def render_store_agreement(
    store,
    *,
    contract_start_date: str = '—',
    payment_days: int = 14,
    terminate_days: int = 30,
) -> str:
    tpl = load_agreement_template()
    show = 'بله' if store.show_code_on_site else 'خیر'
    mapping = {
        'store_name_fa': store.name_fa or store.name or store.id,
        'store_id': store.id,
        'contract_start_date': contract_start_date,
        'referral_param': store.referral_param or 'ref',
        'referral_code': store.referral_code or '',
        'show_code_on_site_fa': show,
        'user_discount_percent': str(store.user_discount_percent or 0),
        'commission_percent': str(store.commission_percent or 0),
        'hold_days': str(store.hold_days or 14),
        'settlement_notes': store.settlement_notes or '—',
        'contract_status': store.contract_status or 'draft',
        'affiliate_enabled': 'بله' if store.affiliate_enabled else 'خیر',
        'payment_days': str(payment_days),
        'terminate_days': str(terminate_days),
    }
    out = tpl
    for key, val in mapping.items():
        out = out.replace('{{' + key + '}}', str(val))
    return out
