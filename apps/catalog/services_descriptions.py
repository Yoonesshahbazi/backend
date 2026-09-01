"""Fetch a one-paragraph game story from Steam / PlayStation Store / Wikipedia.

Used when publishing games and to backfill placeholder/empty descriptions.
Persian UI copy is produced via translate_to_fa when the source is English.
"""
from __future__ import annotations

import logging
import re
import time
import urllib.parse
import urllib.request
from html import unescape
from typing import Optional

from django.db import close_old_connections

from apps.catalog.models import Game

logger = logging.getLogger(__name__)

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)

PLACEHOLDER_PREFIXES = (
    'کشف‌شده از فروشگاه‌ها',
    'افزوده‌شده از پنل فروشنده',
)

_HTML_RE = re.compile(r'(?is)<[^>]+>')
_WS_RE = re.compile(r'\s+')
_EDITION_NOISE = re.compile(
    r'\b('
    r'deluxe|ultimate|gold|complete|definitive|standard|digital|'
    r'edition|bundle|upgrade|season pass|dlc|soundtrack|ost|'
    r'demo|trailer|toolkit|pack|add[- ]on'
    r')\b',
    re.I,
)


def is_placeholder_description(text: str) -> bool:
    raw = (text or '').strip()
    if not raw:
        return True
    return any(raw.startswith(p) for p in PLACEHOLDER_PREFIXES)


def needs_description_refresh(
    game: Game,
    *,
    force: bool = False,
    include_curated: bool = False,
) -> bool:
    from apps.catalog.game_stories import is_curated_game_story

    if is_curated_game_story(game.id) and not include_curated:
        return False
    if force:
        return True
    return is_placeholder_description(game.description or '')


def _http_get(url: str, *, timeout: int = 30) -> bytes:
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': UA,
            'Accept': 'application/json,text/html,*/*',
            'Accept-Language': 'en-US,en;q=0.9',
        },
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()


def _http_get_json(url: str, *, timeout: int = 30):
    return json_loads_safe(_http_get(url, timeout=timeout))


def json_loads_safe(raw: bytes):
    import json

    return json.loads(raw.decode('utf-8', errors='replace'))


def _strip_html(html: str) -> str:
    text = _HTML_RE.sub(' ', html or '')
    text = unescape(text)
    text = text.replace('\xa0', ' ')
    return _WS_RE.sub(' ', text).strip()


_PS_BOILERPLATE = re.compile(
    r'(?is)'
    r'(?:'
    r'to play this game on ps5.*?see playstation\.com/bc for more details\.?\s*'
    r'|this game requires a playstation.*?account\.?\s*'
    r'|online features require.*?account\.?\s*'
    r'|in-game purchases.*?optional\.?\s*'
    r'|ps[45] version.*?(?:\.|$)\s*'
    r')'
)


def _clean_store_blurb(text: str) -> str:
    raw = _strip_html(text)
    if not raw:
        return ''
    raw = _PS_BOILERPLATE.sub(' ', raw)
    raw = _WS_RE.sub(' ', raw).strip()
    return raw


def _one_paragraph(text: str, *, max_chars: int = 700) -> str:
    raw = _clean_store_blurb(text)
    if not raw:
        return ''
    # Prefer first real paragraph break
    parts = re.split(r'\n\s*\n|\r\n\s*\r\n', raw)
    candidates = [p.strip() for p in parts if p and p.strip()]
    para = ''
    for p in candidates:
        # skip leftover platform notices
        low = p.lower()
        if 'playstation.com/bc' in low or low.startswith('to play this game'):
            continue
        if len(p) >= 60:
            para = p
            break
    if not para:
        para = (candidates[0] if candidates else raw).strip()
    if len(para) < 80 and len(candidates) > 1:
        para = ' '.join(candidates[:2])
    para = _WS_RE.sub(' ', para).strip()
    if len(para) <= max_chars:
        return para
    cut = para[:max_chars]
    # break on sentence end if possible
    m = re.search(r'^(.*[.!?…])\s+', cut)
    if m and len(m.group(1)) >= 120:
        return m.group(1).strip()
    sp = cut.rfind(' ')
    if sp > 120:
        return cut[:sp].rstrip(' ,;:') + '…'
    return cut.rstrip(' ,;:') + '…'


def _norm(s: str) -> str:
    return re.sub(r'[^a-z0-9]+', ' ', (s or '').lower()).strip()


_SCORE_NOISE_WORDS = {
    'the',
    'a',
    'an',
    'of',
    'and',
    'edition',
    'ultimate',
    'deluxe',
    'standard',
    'definitive',
    'complete',
    'gold',
    'digital',
    'remastered',
    'remake',
    'game',
    'year',
    'goty',
}


def _title_score(query: str, candidate: str) -> int:
    q = _norm(query)
    c = _norm(candidate)
    if not q or not c:
        return -99
    score = 0
    if q == c:
        score += 50
    if q in c:
        score += 16
    if c in q:
        score += 12
    qw, cw = set(q.split()), set(c.split())
    if qw:
        score += int(16 * len(qw & cw) / len(qw))
    cw_clean = {w for w in cw if w not in _SCORE_NOISE_WORDS}
    qw_clean = {w for w in qw if w not in _SCORE_NOISE_WORDS} or qw
    extra = cw_clean - qw_clean
    # "Control" must not win over "Mind Control Delete"
    if len(qw_clean) <= 2 and extra:
        score -= 12 * len(extra)
    if len(cw_clean) > len(qw_clean) + 2:
        score -= 10
    if _EDITION_NOISE.search(c) and not _EDITION_NOISE.search(q):
        score -= 4
    if re.search(r'\b(soundtrack|ost|dlc|trailer|demo|toolkit|bundle|upgrade)\b', c):
        score -= 16
    return score


def _search_titles_for(game: Game) -> list[str]:
    from apps.catalog.management.commands.fetch_game_covers import search_titles_for

    return search_titles_for(game)


def resolve_steam_appid(title: str) -> Optional[str]:
    q = urllib.parse.quote(title)
    items: list[dict] = []
    try:
        items = _http_get_json(f'https://steamcommunity.com/actions/SearchApps/{q}') or []
    except Exception:
        items = []
    if not items:
        try:
            data = _http_get_json(
                'https://store.steampowered.com/api/storesearch/'
                f'?term={q}&l=english&cc=US'
            )
            items = [
                {'appid': str(i['id']), 'name': i.get('name', '')}
                for i in (data.get('items') or [])
            ]
        except Exception:
            items = []

    best = None
    best_score = -1
    for it in items[:10]:
        name = it.get('name') or ''
        score = _title_score(title, name)
        if score > best_score:
            best_score = score
            best = it
    # 24 avoids weak substring hits like Minecraft → Minecraft Dungeons.
    if not best or best_score < 24:
        return None
    appid = best.get('appid') or best.get('id')
    return str(appid) if appid else None


def fetch_steam_description(title: str) -> str:
    appid = resolve_steam_appid(title)
    if not appid:
        return ''
    try:
        data = _http_get_json(
            f'https://store.steampowered.com/api/appdetails?appids={appid}&l=english'
        )
    except Exception as exc:
        logger.debug('steam appdetails failed %s: %s', appid, exc)
        return ''
    payload = (data or {}).get(str(appid)) or {}
    if not payload.get('success'):
        return ''
    info = payload.get('data') or {}
    # Prefer short_description; fall back to first para of detailed
    short = _one_paragraph(info.get('short_description') or '')
    if short and len(short) >= 60:
        return short
    detailed = _one_paragraph(info.get('detailed_description') or '')
    return detailed


def _ps_search_product_id(title: str) -> str:
    q = urllib.parse.quote(title)
    url = (
        'https://store.playstation.com/store/api/chihiro/00_09_000/tumbler/'
        f'US/en/999/{q}?suggested_size=12&limit=12'
    )
    try:
        data = _http_get_json(url, timeout=40)
    except Exception as exc:
        logger.debug('ps search failed %s: %s', title, exc)
        return ''
    links = data.get('links') or []
    best_id = ''
    best_score = -1
    for link in links:
        name = link.get('name') or link.get('short_name') or ''
        cid = link.get('id') or ''
        ctype = (link.get('game_contentType') or link.get('content_type') or '').lower()
        score = _title_score(title, name)
        if 'full game' in ctype or ctype in ('1', 'game'):
            score += 4
        if 'bundle' in ctype or 'add-on' in ctype or 'avatar' in name.lower():
            score -= 10
        if score > best_score and cid:
            best_score = score
            best_id = cid
    if best_score < 20:
        return ''
    return best_id


def fetch_playstation_description(title: str) -> str:
    cid = _ps_search_product_id(title)
    if not cid:
        return ''
    url = (
        'https://store.playstation.com/store/api/chihiro/00_09_000/container/'
        f'US/en/999/{urllib.parse.quote(cid)}'
    )
    try:
        data = _http_get_json(url, timeout=40)
    except Exception as exc:
        logger.debug('ps detail failed %s: %s', cid, exc)
        return ''
    # Confirm name still matches
    name = data.get('name') or data.get('title_name') or ''
    if name and _title_score(title, name) < 10:
        return ''
    long_desc = data.get('long_desc') or ''
    return _one_paragraph(long_desc)


def fetch_wikipedia_description(title: str) -> str:
    variants = [
        title,
        f'{title} (video game)',
        title.replace(':', ''),
        title.replace("'", ''),
        title.replace('’', ''),
    ]
    seen = set()
    for v in variants:
        v = (v or '').strip()
        if not v or v.lower() in seen:
            continue
        seen.add(v.lower())
        slug = urllib.parse.quote(v.replace(' ', '_'))
        try:
            data = _http_get_json(
                f'https://en.wikipedia.org/api/rest_v1/page/summary/{slug}',
                timeout=25,
            )
        except Exception:
            continue
        if (data.get('type') or '') == 'disambiguation':
            continue
        extract = data.get('extract') or ''
        para = _one_paragraph(extract)
        # Prefer pages that look like games
        low = para.lower()
        if para and (
            'video game' in low
            or 'developed' in low
            or 'published' in low
            or 'game' in low
        ):
            return para
        if para and len(para) >= 100:
            return para
    return ''


def _looks_like_story(text: str) -> bool:
    low = (text or '').lower()
    if len(text or '') < 60:
        return False
    if 'playstation.com/bc' in low or low.startswith('to play this game'):
        return False
    # Edition packaging blurbs are weak as "داستان بازی".
    if re.search(
        r'\b(contains the main game|includes the full game|great value package|'
        r'all previously released|season pass|upgrade to)\b',
        low,
    ):
        return False
    return True


def fetch_raw_description(game: Game) -> tuple[str, str]:
    """Return (english_paragraph, source_label)."""
    console = (game.console or '').lower()
    titles = _search_titles_for(game)

    # Collect candidates and pick the best story-like blurb.
    order: list[str]
    if console == 'playstation':
        order = ['playstation', 'steam', 'wikipedia']
    elif console == 'xbox':
        order = ['steam', 'wikipedia', 'playstation']
    else:
        order = ['steam', 'playstation', 'wikipedia']

    best = ''
    best_source = ''
    best_score = -1
    for source in order:
        for title in titles[:4]:
            try:
                if source == 'steam':
                    text = fetch_steam_description(title)
                elif source == 'playstation':
                    text = fetch_playstation_description(title)
                else:
                    text = fetch_wikipedia_description(title)
            except Exception as exc:
                logger.debug('%s fetch error for %s: %s', source, title, exc)
                text = ''
            time.sleep(0.12)
            if not _looks_like_story(text):
                continue
            score = len(text)
            if source == 'steam':
                score += 40
            elif source == 'playstation':
                score += 35
            else:
                score += 20
            if 'video game' in text.lower():
                score += 15
            if score > best_score:
                best_score = score
                best = text
                best_source = source
        # Early exit only after a strong Steam hit (usually best short blurb).
        if best and best_source == 'steam' and len(best) >= 100:
            return best, best_source
    return best, best_source


def _translation_looks_bad(text: str) -> bool:
    low = (text or '').lower()
    if not text:
        return True
    if 'error 500' in low or 'server error' in low or 'that’s an error' in low:
        return True
    if 'please try again later' in low:
        return True
    return False


def to_persian_story(english: str) -> str:
    from apps.common.services_blog import translate_to_fa

    en = _one_paragraph(english, max_chars=700)
    if not en:
        return ''
    # Already mostly Persian?
    fa_chars = len(re.findall(r'[\u0600-\u06FF]', en))
    if fa_chars >= max(40, len(en) // 4):
        return en
    fa = ''
    for attempt in range(2):
        try:
            fa = translate_to_fa(en, max_chars=1600)
        except Exception:
            fa = ''
        if fa and not _translation_looks_bad(fa):
            break
        time.sleep(0.8 * (attempt + 1))
        fa = ''
    if not fa or _translation_looks_bad(fa):
        # Keep English rather than storing translator error pages.
        return en
    return _one_paragraph(fa, max_chars=900) or en


def resolve_game_description(game: Game) -> tuple[str, str]:
    """Fetch + translate. Returns (fa_text, source)."""
    raw, source = fetch_raw_description(game)
    if not raw:
        return '', ''
    fa = to_persian_story(raw)
    return fa, source


def apply_game_description(
    game: Game,
    *,
    force: bool = False,
    save: bool = True,
    include_curated: bool = False,
) -> dict:
    """Fill/replace game.description from official store blurbs when needed."""
    close_old_connections()
    if not needs_description_refresh(
        game,
        force=force,
        include_curated=include_curated,
    ):
        return {'id': game.id, 'updated': False, 'reason': 'kept'}
    fa, source = resolve_game_description(game)
    if not fa:
        return {'id': game.id, 'updated': False, 'reason': 'not_found', 'source': ''}
    game.description = fa
    if save:
        game.save(update_fields=['description', 'updated_at'])
    return {
        'id': game.id,
        'updated': True,
        'source': source,
        'chars': len(fa),
    }


def ensure_game_description(game: Game, *, force: bool = False) -> bool:
    """Best-effort helper for create/publish paths. Never raises."""
    try:
        result = apply_game_description(game, force=force, save=True)
        return bool(result.get('updated'))
    except Exception as exc:
        logger.warning('ensure_game_description failed for %s: %s', game.id, exc)
        return False


def backfill_game_descriptions(
    *,
    game_id: str = '',
    force: bool = False,
    limit: int = 0,
    sleep_s: float = 0.35,
    include_curated: bool = False,
) -> dict:
    qs = Game.objects.all().order_by('id')
    if game_id:
        qs = qs.filter(pk=game_id)
    updated = 0
    skipped = 0
    missing = 0
    errors = 0
    scanned = 0
    for game in qs.iterator(chunk_size=50):
        if not needs_description_refresh(
            game,
            force=force,
            include_curated=include_curated,
        ):
            skipped += 1
            continue
        scanned += 1
        if limit and updated >= limit:
            break
        try:
            result = apply_game_description(
                game,
                force=True,
                save=True,
                include_curated=include_curated,
            )
            if result.get('updated'):
                updated += 1
                logger.info(
                    'description %s ← %s (%s chars)',
                    game.id,
                    result.get('source'),
                    result.get('chars'),
                )
            else:
                missing += 1
        except Exception as exc:
            errors += 1
            logger.warning('backfill %s failed: %s', game.id, exc)
        time.sleep(sleep_s)
        close_old_connections()
    return {
        'scanned': scanned,
        'updated': updated,
        'skipped': skipped,
        'missing': missing,
        'errors': errors,
    }
