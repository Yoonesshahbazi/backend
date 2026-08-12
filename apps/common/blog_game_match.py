"""Match crawled blog headlines to catalog games (title / franchise / version)."""
from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from typing import Iterable

from django.utils.html import escape

# Tokens too generic to count as a catalog hit on their own.
_STOP = frozenset(
    {
        'game',
        'games',
        'review',
        'preview',
        'update',
        'trailer',
        'playstation',
        'xbox',
        'nintendo',
        'steam',
        'pc',
        'ps4',
        'ps5',
        'series',
        'edition',
        'standard',
        'deluxe',
        'ultimate',
        'remastered',
        'definitive',
        'war',
        'part',
        'the',
        'and',
        'of',
        'a',
        'or',
        'ii',
        'iii',
        'بازی',
        'اکانت',
        'قانونی',
    }
)

# Two/three-word tails that collide across franchises.
_WEAK_PHRASES = frozenset(
    {
        'of war',
        'the game',
        'the war',
        'a game',
        'part ii',
        'part 2',
        'part iii',
        'part 3',
        'war of',
        'shadow of',
        'game of the year',
        'of the year',
        'goty',
        'spider man',
        'spiderman',
        'marvels spider man',
    }
)


@dataclass(frozen=True)
class CatalogHit:
    game_id: str
    title: str
    needle: str


def normalize_match_text(text: str) -> str:
    s = (text or '').lower()
    s = re.sub(r'[®™]', '', s)
    s = re.sub(r'[^a-z0-9\u0600-\u06ff\s+]', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def _needles_for_game(game_id: str, title: str, title_fa: str) -> list[str]:
    out: list[str] = []
    for raw in (title, title_fa):
        n = normalize_match_text(raw)
        if len(n) >= 5 and n not in _STOP:
            # Short single-word titles ("Control") collide with English prose.
            n_words = n.split()
            if not (
                len(n_words) == 1 and len(n) < 10 and not re.search(r'\d', n)
            ):
                out.append(n)
            # Drop trailing edition words for franchise/version matching
            trimmed = re.sub(
                r'\b(standard|deluxe|ultimate|definitive|remastered|edition|gold|complete|goty)\b',
                ' ',
                n,
            )
            trimmed = re.sub(
                r'\bgame of the year\b',
                ' ',
                trimmed,
            )
            trimmed = re.sub(r'\s+', ' ', trimmed).strip()
            if (
                len(trimmed) >= 5
                and trimmed != n
                and trimmed not in _WEAK_PHRASES
                and not (
                    len(trimmed.split()) == 1
                    and len(trimmed) < 10
                    and not re.search(r'\d', trimmed)
                )
            ):
                out.append(trimmed)
            # Distinctive tails: "black ops 7", "fc 27", "ghost of yotei"
            words = trimmed.split() if trimmed else n.split()
            for k in (2, 3, 4):
                if len(words) < k:
                    continue
                tail = ' '.join(words[-k:])
                if tail in _STOP or tail in _WEAK_PHRASES:
                    continue
                parts = tail.split()
                if any(p in _STOP for p in parts) and not re.search(r'\d', tail):
                    # Allow "black ops" (ops not stop); block "of war"
                    if k == 2 and (parts[0] in _STOP or parts[1] in _STOP):
                        continue
                if len(tail) >= 6:
                    out.append(tail)
    core = re.sub(r'^(ps|xb)-', '', game_id or '').replace('-', ' ')
    core_n = normalize_match_text(core)
    # Avoid single short id stems ("control", "war") matching random prose.
    if core_n and core_n not in _STOP and core_n not in _WEAK_PHRASES:
        if ' ' in core_n and len(core_n) >= 8:
            out.append(core_n)
        elif re.search(r'\d', core_n) or len(core_n) >= 14:
            out.append(core_n)
    # Unique, longest first for callers that sort
    seen: set[str] = set()
    uniq: list[str] = []
    for n in sorted(out, key=len, reverse=True):
        if n in seen:
            continue
        seen.add(n)
        uniq.append(n)
    return uniq


@lru_cache(maxsize=1)
def _catalog_needles() -> tuple[tuple[str, str, str], ...]:
    """Cached ((needle, game_id, title), ...) longest-first."""
    from apps.catalog.models import Game

    rows: list[tuple[str, str, str]] = []
    for g in Game.objects.filter(legal_account=True).only('id', 'title', 'title_fa'):
        for needle in _needles_for_game(g.id, g.title, g.title_fa):
            rows.append((needle, g.id, g.title or g.title_fa or g.id))
    rows.sort(key=lambda r: (-len(r[0]), r[1]))
    return tuple(rows)


def clear_catalog_match_cache() -> None:
    _catalog_needles.cache_clear()


_OFF_TOPIC_RE = re.compile(
    r"""
    \b(?:rtx|geforce|laptop|notebook|cyberpower|ibuypower|prebuilt|pre-built)\b
    |prime\s+video
    |comic[\s-]?con
    |\bmcu\b
    |doctor\s+doom
    |avengers
    |\btcg\b
    |amazon\s+deal
    |graphics?\s+card
    |کارت\s+گرافیک
    |بدون\s+درایو
    |disc[\s-]?free
    |tom\s+holland
    |zendaya
    |sadie\s+sink
    |brand\s+new\s+day
    |box[\s-]?office
    |won['’]?t\s+play\s+discs
    |sinister\s+six
    |cancelled\s+.{0,40}movie
    |letters?\s+to\s+spider
    |airpods
    |the\s+best\s+deals
    |labor\s+expense
    |all-?digital\s+playstation
    """,
    re.I | re.VERBOSE,
)


def is_off_topic_blog(title: str = '', summary: str = '') -> bool:
    """Hardware / movie / merch news even if a catalog name is mentioned."""
    blob = f'{title or ""} {summary or ""}'
    return bool(_OFF_TOPIC_RE.search(blob))


def _version_digit(title: str) -> str:
    m = re.search(r'\b(\d{1,4})\b', normalize_match_text(title))
    return m.group(1) if m else ''


def match_catalog_game(text: str) -> CatalogHit | None:
    """Return best (longest) catalog game mentioned in title/summary text."""
    hay = normalize_match_text(text)
    if len(hay) < 4:
        return None
    # Trailing studio/joke clauses ("revealed by Crimson Desert studio")
    # must not steal the headline's subject.
    for needle, game_id, title in _catalog_needles():
        if len(needle) < 5:
            continue
        idx = hay.find(needle)
        if idx < 0 or idx >= 90:
            continue
        # Spider-Man 2 ≠ Tom Holland Spider-Man; FC 27 ≠ FC 25
        ver = _version_digit(title)
        if ver and ver not in hay:
            continue
        return CatalogHit(game_id=game_id, title=title, needle=needle)
    return None


def match_catalog_game_from_parts(*parts: str) -> CatalogHit | None:
    """Match the headline only — summary/body names attach the wrong game."""
    title = parts[0] if parts else ''
    return match_catalog_game(title)


def game_price_cta_html(hit: CatalogHit) -> str:
    label = f'مقایسه قیمت اکانت {escape(hit.title)}'
    return (
        f'<p class="blog-cta">'
        f'<a class="blog-cta-link" href="/game/{escape(hit.game_id)}">{label}</a>'
        f'</p>'
    )


def body_has_game_cta(body_html: str, game_id: str = '') -> bool:
    body = body_html or ''
    if game_id and f'/game/{game_id}' in body:
        return True
    return 'blog-cta-link' in body and '/game/' in body


def should_index_matched_post(
    *,
    body_html: str,
    cover_image: str,
    hit: CatalogHit | None,
) -> bool:
    """Quality gate after a catalog match — avoid indexing empty shells."""
    if not hit:
        return False
    text = re.sub(r'<[^>]+>', ' ', body_html or '')
    words = len(text.split())
    if words < 120 and not (cover_image or '').strip():
        return False
    return words >= 80 or bool((cover_image or '').strip())


def iter_enrichable_posts(qs: Iterable):
    """Yield posts that look like crawled news (hex slug suffix)."""
    hex_slug = re.compile(r'-[0-9a-f]{6,}$', re.I)
    for post in qs:
        if hex_slug.search(post.slug or ''):
            yield post
