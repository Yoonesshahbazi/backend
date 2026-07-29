"""Console-aware cover URL resolution with caching and per-game time budget.

Rules:
  - PlayStation games → PlayStation Store (chihiro)
  - Xbox games → Steam (storesearch tiny_image + appdetails), Steam CDN fallback
  - Cache steam_appid / ps_product_id to avoid repeat searches
  - Hard budget (default 60s) per game — then skip to the next
"""
from __future__ import annotations

import json
import logging
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Optional

from django.conf import settings

from apps.catalog.management.commands.fetch_game_covers import search_titles_for
from apps.catalog.models import Game

logger = logging.getLogger(__name__)

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)

DEFAULT_BUDGET_SECONDS = 60.0
FAIL_COOLDOWN_SECONDS = 6 * 3600  # skip re-fetch for a few hours after hard fail
# Fuzzy token overlap alone used to accept wrong-year hits (FC 25→27) at score≥2.
STEAM_ACCEPT_SCORE = 12
PS_ACCEPT_SCORE = 12


class BudgetExceeded(Exception):
    """Raised when the per-game time budget is exhausted."""


def _cache_path() -> Path:
    root = Path(str(getattr(settings, 'MEDIA_ROOT', '') or Path('media')))
    try:
        root.mkdir(parents=True, exist_ok=True)
    except Exception:
        pass
    return root / 'cover_source_cache.json'


def _load_cache() -> dict[str, Any]:
    path = _cache_path()
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except Exception:
        return {}


def _save_cache(cache: dict[str, Any]) -> None:
    path = _cache_path()
    try:
        path.write_text(
            json.dumps(cache, ensure_ascii=False, indent=0, sort_keys=True),
            encoding='utf-8',
        )
    except Exception:
        logger.debug('cover cache save failed', exc_info=True)


def _cache_get(game_id: str) -> dict[str, Any]:
    return dict((_load_cache().get(game_id) or {}))


def _cache_put(game_id: str, **fields: Any) -> None:
    cache = _load_cache()
    row = dict(cache.get(game_id) or {})
    row.update(fields)
    row['updated_at'] = time.time()
    cache[game_id] = row
    _save_cache(cache)


def _cache_clear_store_ids(game_id: str) -> None:
    """Drop sticky Steam/PS ids so a wrong-year cache cannot stick forever."""
    cache = _load_cache()
    row = dict(cache.get(game_id) or {})
    for key in (
        'steam_appid',
        'steam_tiny_image',
        'steam_name',
        'ps_product_id',
        'ps_name',
        'cover_url',
        'source',
        'fail_until',
        'last_error',
    ):
        row.pop(key, None)
    row['updated_at'] = time.time()
    cache[game_id] = row
    _save_cache(cache)


def _http_get(url: str, *, timeout: float, deadline: float) -> bytes:
    remaining = deadline - time.monotonic()
    if remaining <= 0.05:
        raise BudgetExceeded()
    t = max(0.5, min(float(timeout), remaining))
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': UA,
            'Accept': 'application/json,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
        },
    )
    with urllib.request.urlopen(req, timeout=t) as res:
        return res.read()


def _http_get_json(url: str, *, timeout: float, deadline: float) -> Any:
    return json.loads(_http_get(url, timeout=timeout, deadline=deadline).decode('utf-8', 'replace'))


def _url_ok(url: str, *, deadline: float, min_bytes: int = 1500) -> bool:
    if not url:
        return False
    try:
        data = _http_get(url, timeout=12, deadline=deadline)
        return len(data) >= min_bytes
    except BudgetExceeded:
        raise
    except Exception:
        return False


def _first_ok(urls: list[str], *, deadline: float, min_bytes: int = 1500) -> str:
    for url in urls:
        if time.monotonic() >= deadline:
            raise BudgetExceeded()
        if _url_ok(url, deadline=deadline, min_bytes=min_bytes):
            return url
    return ''


def _norm_title(s: str) -> str:
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()


def cover_titles_compatible(query: str, candidate: str) -> bool:
    """False for a different year/sequel/franchise or a non-game store entry.

    Uses the same gate as the cover middleware so a search hit can never bypass
    checks the audit would later flag (FC 25≠27, BO2≠BO3, trials, soundtracks).
    """
    from apps.catalog.image_pipeline import cover_title_reason

    return cover_title_reason(query, candidate) is None


def _steam_score(query: str, candidate: str) -> int:
    """Score a Steam store name for cover matching. Version mismatches → -99."""
    if not cover_titles_compatible(query, candidate):
        return -99
    q = _norm_title(query)
    c = _norm_title(candidate)
    if not q or not c:
        return -99
    score = 0
    if q == c:
        score += 20
    if q in c:
        score += 10
    if c in q:
        score += 8
    score += len(set(q.split()) & set(c.split()))
    if re.search(r'\b(soundtrack|ost|dlc|trailer|demo|toolkit|bundle|upgrade)\b', c):
        score -= 8
    return score


def steam_search_all(
    title: str, *, deadline: float, limit: int = 3
) -> list[dict[str, Any]]:
    """Accepted Steam matches, best first.

    More than one is kept because the top hit is sometimes a placeholder app
    with no artwork at all — the runner then falls through to the next.
    """
    hits: list[dict[str, Any]] = []
    for item in _steam_search_items(title, deadline=deadline)[:10]:
        name = item.get('name') or ''
        score = _steam_score(title, name)
        if score < STEAM_ACCEPT_SCORE:
            continue
        appid = str(item.get('id') or item.get('appid') or '').strip()
        if not appid:
            continue
        hits.append(
            {
                'appid': appid,
                'name': name,
                'tiny_image': (item.get('tiny_image') or '').strip(),
                'score': score,
            }
        )
    hits.sort(key=lambda h: h['score'], reverse=True)
    return hits[: max(1, int(limit))]


def steam_search(title: str, *, deadline: float) -> dict[str, Any]:
    """Return {appid, name, tiny_image} for best Steam match."""
    items = _steam_search_items(title, deadline=deadline)
    best = None
    best_score = -1
    for it in items[:10]:
        name = it.get('name') or ''
        score = _steam_score(title, name)
        if score > best_score:
            best_score = score
            best = it
    if not best or best_score < STEAM_ACCEPT_SCORE:
        return {}
    appid = str(best.get('id') or best.get('appid') or '').strip()
    if not appid:
        return {}
    return {
        'appid': appid,
        'name': best.get('name') or '',
        'tiny_image': (best.get('tiny_image') or '').strip(),
    }


def _steam_search_items(title: str, *, deadline: float) -> list[dict[str, Any]]:
    q = urllib.parse.quote(title)
    items: list[dict[str, Any]] = []
    try:
        data = _http_get_json(
            'https://store.steampowered.com/api/storesearch/'
            f'?term={q}&l=english&cc=US',
            timeout=20,
            deadline=deadline,
        )
        items = list(data.get('items') or [])
    except BudgetExceeded:
        raise
    except Exception:
        items = []

    if not items:
        try:
            raw = _http_get_json(
                f'https://steamcommunity.com/actions/SearchApps/{q}',
                timeout=15,
                deadline=deadline,
            )
            items = [
                {
                    'id': it.get('appid') or it.get('id'),
                    'name': it.get('name') or '',
                    'tiny_image': '',
                }
                for it in (raw or [])
            ]
        except BudgetExceeded:
            raise
        except Exception:
            items = []

    return items


def steam_cover_candidates(appid: str, *, tiny_image: str = '', deadline: float) -> list[str]:
    """Build ordered cover URL candidates — portrait box art first."""
    urls: list[str] = []
    # Prefer vertical library art for catalog cards (aspect ~3:4).
    base = f'https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/'
    urls.extend(
        [
            f'{base}library_600x900_2x.jpg',
            f'{base}library_600x900.jpg',
        ]
    )

    # Hashed akamai URLs from appdetails as secondary (often landscape).
    try:
        data = _http_get_json(
            f'https://store.steampowered.com/api/appdetails?appids={appid}&l=english',
            timeout=18,
            deadline=deadline,
        )
        info = ((data or {}).get(str(appid)) or {}).get('data') or {}
        for key in ('capsule_imagev5', 'capsule_image', 'header_image'):
            u = (info.get(key) or '').strip()
            if u:
                urls.append(u)
    except BudgetExceeded:
        raise
    except Exception:
        pass

    if tiny_image:
        urls.append(tiny_image)

    urls.extend(
        [
            f'{base}header.jpg',
            f'{base}capsule_616x353.jpg',
        ]
    )

    # Dedupe preserve order
    out: list[str] = []
    seen: set[str] = set()
    for u in urls:
        if u and u not in seen:
            seen.add(u)
            out.append(u)
    return out


def steam_cover_source_list(
    title: str, *, game_id: str, deadline: float, max_hits: int = 3
) -> list[tuple[str, list[str]]]:
    """[(store name, ordered cover URLs)] for the top accepted Steam matches.

    Several matches are returned because the top hit is occasionally a
    placeholder app whose artwork URLs all 404.
    """
    cached = _cache_get(game_id)
    name = str(cached.get('steam_name') or '').strip()
    if name and not cover_titles_compatible(title, name):
        _cache_clear_store_ids(game_id)

    out: list[tuple[str, list[str]]] = []
    for hit in steam_search_all(title, deadline=deadline, limit=max_hits):
        urls = steam_cover_candidates(
            hit['appid'], tiny_image=hit.get('tiny_image') or '', deadline=deadline
        )
        if urls:
            out.append((hit.get('name') or title, urls))
    return out


def steam_cover_sources(
    title: str, *, game_id: str, deadline: float
) -> tuple[str, list[str]]:
    """(matched store name, ordered cover URLs) for the best Steam match."""
    hits = steam_cover_source_list(
        title, game_id=game_id, deadline=deadline, max_hits=1
    )
    return hits[0] if hits else ('', [])


def playstation_cover_sources(
    title: str, *, game_id: str, deadline: float
) -> tuple[str, list[str]]:
    """(matched PS Store name, ordered cover URLs) for the cover middleware."""
    cached = _cache_get(game_id)
    product_id = str(cached.get('ps_product_id') or '').strip()
    name = str(cached.get('ps_name') or '').strip()
    images: list[dict[str, Any]] = []

    if product_id and name and not cover_titles_compatible(title, name):
        _cache_clear_store_ids(game_id)
        product_id = ''
        name = ''

    if not product_id:
        q = urllib.parse.quote(title)
        url = (
            'https://store.playstation.com/store/api/chihiro/00_09_000/tumbler/'
            f'US/en/999/{q}?suggested_size=12&limit=12'
        )
        try:
            data = _http_get_json(url, timeout=25, deadline=deadline)
        except BudgetExceeded:
            raise
        except Exception:
            return '', []
        best = None
        best_score = -1
        for link in data.get('links') or []:
            cand_name = link.get('name') or link.get('short_name') or ''
            cid = link.get('id') or ''
            ctype = (
                link.get('game_contentType') or link.get('content_type') or ''
            ).lower()
            score = _ps_score(title, cand_name)
            if 'full game' in ctype or ctype in ('1', 'game'):
                score += 4
            if 'bundle' in ctype or 'add-on' in ctype:
                score -= 8
            if score > best_score and cid:
                best_score = score
                best = link
        if not best or best_score < PS_ACCEPT_SCORE:
            return '', []
        product_id = str(best.get('id') or '')
        name = best.get('name') or ''
        images = list(best.get('images') or [])
        _cache_put(game_id, ps_product_id=product_id, ps_name=name)

    if not images and product_id:
        try:
            detail = _http_get_json(
                'https://store.playstation.com/store/api/chihiro/00_09_000/container/'
                f'US/en/999/{urllib.parse.quote(product_id)}',
                timeout=25,
                deadline=deadline,
            )
            images = list(detail.get('images') or [])
        except BudgetExceeded:
            raise
        except Exception:
            images = []

    ordered: list[str] = []
    for preferred in (10, 12, 13, 1, 2):
        for im in images:
            if int(im.get('type') or -1) == preferred:
                u = (im.get('url') or '').strip()
                if u and u not in ordered:
                    ordered.append(u)
    for im in images:
        u = (im.get('url') or '').strip()
        if u and u not in ordered:
            ordered.append(u)
    return name or title, ordered


def wikipedia_cover_sources(
    title: str, *, deadline: float
) -> list[tuple[str, list[str]]]:
    """[(article title, [box art URLs])] — last resort for portrait box art.

    Storefronts sometimes expose only landscape banners (or nothing) for newer
    listings; Wikipedia keeps the real box art.
    """
    out: list[tuple[str, list[str]]] = []
    seen: set[str] = set()
    for variant in (title, f'{title} (video game)'):
        # Wikipedia titles keep ":" and "()" literal — encoding them 404s.
        slug = urllib.parse.quote(variant.replace(' ', '_'), safe=':()!,\'')
        try:
            data = _http_get_json(
                f'https://en.wikipedia.org/api/rest_v1/page/summary/{slug}',
                timeout=15,
                deadline=deadline,
            )
        except BudgetExceeded:
            raise
        except Exception:
            continue
        if (data or {}).get('type') == 'disambiguation':
            continue
        # "Foo (2022 video game)" would read as a version token to the matcher.
        page_title = re.sub(r'\s*\([^)]*\)\s*$', '', data.get('title') or variant)
        urls = []
        for key in ('originalimage', 'thumbnail'):
            src = ((data.get(key) or {}).get('source') or '').strip()
            if src and src not in seen:
                seen.add(src)
                urls.append(src)
        if urls:
            out.append((page_title, urls))
    return out


def resolve_steam_cover(title: str, *, game_id: str, deadline: float) -> str:
    cached = _cache_get(game_id)
    appid = str(cached.get('steam_appid') or '').strip()
    tiny = str(cached.get('steam_tiny_image') or '').strip()
    cached_name = str(cached.get('steam_name') or '').strip()

    # Sticky wrong-year cache (e.g. FC 27 stored for FC 25 query) → drop and re-search.
    if appid and cached_name and not cover_titles_compatible(title, cached_name):
        _cache_clear_store_ids(game_id)
        appid = ''
        tiny = ''
        cached_name = ''

    if not appid:
        hit = steam_search(title, deadline=deadline)
        if not hit:
            return ''
        appid = hit['appid']
        tiny = hit.get('tiny_image') or ''
        _cache_put(
            game_id,
            steam_appid=appid,
            steam_tiny_image=tiny,
            steam_name=hit.get('name') or '',
        )
    elif not tiny:
        # Refresh tiny_image opportunistically via search if budget allows
        try:
            hit = steam_search(title, deadline=deadline)
            if hit.get('appid') == appid and hit.get('tiny_image'):
                tiny = hit['tiny_image']
                _cache_put(game_id, steam_tiny_image=tiny)
            elif hit and hit.get('appid') and hit['appid'] != appid:
                # Better version-matched hit found — switch.
                appid = hit['appid']
                tiny = hit.get('tiny_image') or ''
                _cache_put(
                    game_id,
                    steam_appid=appid,
                    steam_tiny_image=tiny,
                    steam_name=hit.get('name') or '',
                )
        except BudgetExceeded:
            raise
        except Exception:
            pass

    candidates = steam_cover_candidates(appid, tiny_image=tiny, deadline=deadline)
    url = _first_ok(candidates, deadline=deadline, min_bytes=1200)
    if url:
        _cache_put(game_id, cover_url=url, source='steam')
    return url


def _ps_score(query: str, candidate: str) -> int:
    from apps.catalog.services_descriptions import _title_score

    if not cover_titles_compatible(query, candidate):
        return -99
    return int(_title_score(query, candidate))


def resolve_playstation_cover(title: str, *, game_id: str, deadline: float) -> str:
    cached = _cache_get(game_id)
    product_id = str(cached.get('ps_product_id') or '').strip()
    cached_ps_name = str(cached.get('ps_name') or '').strip()
    images: list[dict[str, Any]] = []

    if product_id and cached_ps_name and not cover_titles_compatible(title, cached_ps_name):
        _cache_clear_store_ids(game_id)
        product_id = ''
        cached_ps_name = ''

    if not product_id:
        q = urllib.parse.quote(title)
        url = (
            'https://store.playstation.com/store/api/chihiro/00_09_000/tumbler/'
            f'US/en/999/{q}?suggested_size=12&limit=12'
        )
        try:
            data = _http_get_json(url, timeout=25, deadline=deadline)
        except BudgetExceeded:
            raise
        except Exception:
            return ''
        links = data.get('links') or []
        best = None
        best_score = -1
        for link in links:
            name = link.get('name') or link.get('short_name') or ''
            cid = link.get('id') or ''
            ctype = (
                link.get('game_contentType') or link.get('content_type') or ''
            ).lower()
            score = _ps_score(title, name)
            if 'full game' in ctype or ctype in ('1', 'game'):
                score += 4
            if 'bundle' in ctype or 'add-on' in ctype:
                score -= 8
            if score > best_score and cid:
                best_score = score
                best = link
        if not best or best_score < PS_ACCEPT_SCORE:
            return ''
        product_id = str(best.get('id') or '')
        images = list(best.get('images') or [])
        _cache_put(
            game_id,
            ps_product_id=product_id,
            ps_name=best.get('name') or '',
        )
    else:
        # Fetch container for images when cached id has no image list
        try:
            detail = _http_get_json(
                'https://store.playstation.com/store/api/chihiro/00_09_000/container/'
                f'US/en/999/{urllib.parse.quote(product_id)}',
                timeout=25,
                deadline=deadline,
            )
            images = list(detail.get('images') or [])
        except BudgetExceeded:
            raise
        except Exception:
            images = []

    if not images and product_id:
        try:
            detail = _http_get_json(
                'https://store.playstation.com/store/api/chihiro/00_09_000/container/'
                f'US/en/999/{urllib.parse.quote(product_id)}',
                timeout=25,
                deadline=deadline,
            )
            images = list(detail.get('images') or [])
        except BudgetExceeded:
            raise
        except Exception:
            images = []

    # Prefer master cover (type 10), then others
    ordered: list[str] = []
    for preferred in (10, 12, 13, 1, 2):
        for im in images:
            if int(im.get('type') or -1) == preferred:
                u = (im.get('url') or '').strip()
                if u:
                    ordered.append(u)
    for im in images:
        u = (im.get('url') or '').strip()
        if u and u not in ordered:
            ordered.append(u)

    url = _first_ok(ordered, deadline=deadline, min_bytes=2000)
    if url:
        _cache_put(game_id, cover_url=url, source='playstation')
    return url


def resolve_cover_url_for_game(
    game: Game,
    *,
    budget_seconds: float = DEFAULT_BUDGET_SECONDS,
) -> str:
    """Resolve a remote cover URL for one game within a hard time budget."""
    deadline = time.monotonic() + max(5.0, float(budget_seconds))
    cached = _cache_get(game.id)
    game_title = (game.title or game.title_fa or '').strip()

    # Drop sticky wrong-year store ids before anything else.
    for name_key in ('steam_name', 'ps_name'):
        cached_name = str(cached.get(name_key) or '').strip()
        if game_title and cached_name and not cover_titles_compatible(
            game_title, cached_name
        ):
            _cache_clear_store_ids(game.id)
            cached = _cache_get(game.id)
            break

    fail_until = float(cached.get('fail_until') or 0)
    if fail_until and time.time() < fail_until:
        return str(cached.get('cover_url') or '')

    # Reuse last known good remote URL if still fetchable (cheap).
    cached_url = str(cached.get('cover_url') or '').strip()
    if cached_url.startswith('http'):
        try:
            if _url_ok(cached_url, deadline=deadline, min_bytes=1200):
                return cached_url
        except BudgetExceeded:
            return ''
        except Exception:
            pass

    titles = search_titles_for(game)
    console = (game.console or 'playstation').lower()

    try:
        if console == 'xbox':
            for title in titles:
                if time.monotonic() >= deadline:
                    raise BudgetExceeded()
                url = resolve_steam_cover(title, game_id=game.id, deadline=deadline)
                if url:
                    return url
            return ''

        # PlayStation (default)
        for title in titles:
            if time.monotonic() >= deadline:
                raise BudgetExceeded()
            url = resolve_playstation_cover(
                title, game_id=game.id, deadline=deadline
            )
            if url:
                return url
        # Soft fallback: Steam art for PS titles when PS store miss
        # (still within remaining budget). Prefer exact titles only (skip
        # year-changing fallbacks that appear later in search_titles_for).
        for title in titles[:3]:
            if time.monotonic() >= deadline:
                raise BudgetExceeded()
            url = resolve_steam_cover(title, game_id=game.id, deadline=deadline)
            if url:
                return url
        return ''
    except BudgetExceeded:
        _cache_put(
            game.id,
            fail_until=time.time() + FAIL_COOLDOWN_SECONDS,
            last_error='budget_exceeded',
        )
        logger.info('cover budget exceeded for %s', game.id)
        return ''
    except Exception as exc:
        _cache_put(
            game.id,
            fail_until=time.time() + FAIL_COOLDOWN_SECONDS,
            last_error=str(exc)[:120],
        )
        logger.info('cover resolve failed for %s: %s', game.id, exc)
        return ''
