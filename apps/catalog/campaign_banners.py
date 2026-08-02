"""Homepage campaign slides — shown ahead of sponsors / featured games."""

from __future__ import annotations

# Campaigns (kind=campaign) link to on-site paths, or to an absolute URL for
# our own off-site destinations (Telegram channel).
HOME_CAMPAIGN_BANNERS: list[dict] = [
    {
        'id': 'campaign-cm-channel',
        'kind': 'campaign',
        'title': 'Coremega on Telegram',
        'title_fa': 'کانال تلگرامی کورمگا فعال شد',
        'banner': '/banners/campaign-cm-channel.webp',
        'label': 'تلگرام',
        'link_url': 'https://t.me/coremega_game',
        'store_id': None,
        'game_id': None,
        'platform': 'کمپین',
        'score': None,
    },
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
