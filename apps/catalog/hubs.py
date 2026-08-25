"""Launch-hub games that stay listable before that channel has offers.

Keep in sync with `ALWAYS_INDEX_GAME_IDS` / `isGta6GameId` on the front.
"""
from __future__ import annotations

import re

HUB_GAME_IDS: frozenset[str] = frozenset(
    {
        'ps-gta6',
        'ps-gta-vi',
        'ps-gta-vi-standard-edition',
        'ps-gta-vi-ultimate-edition',
        'ps-ea-fc-27',
    }
)

GTA6_GAME_IDS: frozenset[str] = frozenset(
    {
        'ps-gta6',
        'ps-gta-vi',
        'ps-gta-vi-standard-edition',
        'ps-gta-vi-ultimate-edition',
    }
)

# Canonical catalog row for the legal buy-path table.
GTA6_PRIMARY_ID = 'ps-gta6'

_GTA6_QUERY = re.compile(
    r'(gta\s*6|gta6|gta\s*vi|gtavi|grand theft auto\s*(6|vi)|'
    r'جی\s*تی\s*ای\s*[6۶]|جی‌تی‌ای\s*[6۶])',
    re.IGNORECASE,
)


def is_gta6_search_query(raw: str) -> bool:
    """True for GTA 6 / VI intent — not a bare «gta» that should keep GTA V."""
    q = (raw or '').replace('\u200c', ' ').replace('\u200d', '')
    return bool(_GTA6_QUERY.search(q))
