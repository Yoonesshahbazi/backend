"""Homepage campaign slides — shown ahead of sponsors / featured games."""

from __future__ import annotations

# Internal campaigns (kind=campaign) link to on-site paths via link_url.
HOME_CAMPAIGN_BANNERS: list[dict] = [
    {
        'id': 'campaign-gta6',
        'kind': 'campaign',
        'title': 'Grand Theft Auto VI',
        'title_fa': 'جی‌تی‌ای ۶ — اخبار و قیمت اکانت قانونی',
        'banner': '/banners/gta-6.webp',
        'label': 'جی‌تی‌ای',
        'link_url': '/blog/gheymat-account-gta-6',
        'store_id': None,
        'game_id': None,
        'platform': 'کمپین',
        'score': None,
    },
]
