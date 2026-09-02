"""Homepage campaign slides — shown ahead of sponsors / featured games."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from typing import Any

# Iran (+03:30). Keep in sync with front src/utils/blogPinnedHero.js
GTA6_GAMEPLAY_NEWS_UNTIL = '2026-09-11T23:59:00+03:30'
GTA6_NETFLIX_NEWS_UNTIL = GTA6_GAMEPLAY_NEWS_UNTIL  # alias for older imports
_IRAN = timezone(timedelta(hours=3, minutes=30))

# Campaigns (kind=campaign) link to on-site paths, or to an absolute URL for
# our own off-site destinations (Telegram channel).
HOME_CAMPAIGN_BANNERS: list[dict] = [
    {
        'id': 'campaign-gta6-netflix',
        'kind': 'campaign',
        'title': 'GTA 6 gameplay review',
        'title_fa': 'نقد و بررسی جی‌تی‌ای ۶؛ گیم‌پلی رسمی GTA 6',
        'banner': '/banners/gta6-netflix-cover.webp',
        'label': 'خبر',
        'link_url': '/blog/khabar-gta-6-gameplay-netflix',
        'store_id': None,
        'game_id': None,
        'platform': 'کمپین',
        'score': None,
        'until': GTA6_GAMEPLAY_NEWS_UNTIL,
    },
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
        'title_fa': 'جی‌تی‌ای ۶ — مسیر خرید اکانت قانونی',
        'banner': '/banners/gta-6.webp',
        'label': 'جی‌تی‌ای',
        'link_url': '/landing/gta6',
        'store_id': None,
        'game_id': None,
        'platform': 'کمپین',
        'score': None,
    },
]


def _parse_until(value: str) -> datetime | None:
    raw = (value or '').strip()
    if not raw:
        return None
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=_IRAN)
    return dt


def campaign_is_live(row: dict[str, Any], *, now: datetime | None = None) -> bool:
    end = _parse_until(str(row.get('until') or ''))
    if end is None:
        return True
    clock = now or datetime.now(_IRAN)
    if clock.tzinfo is None:
        clock = clock.replace(tzinfo=_IRAN)
    return clock < end


def live_home_campaign_banners(*, now: datetime | None = None) -> list[dict]:
    """Campaigns still within optional `until` (homepage carousel order)."""
    return [row for row in HOME_CAMPAIGN_BANNERS if campaign_is_live(row, now=now)]
