"""
Download missing game cover images (Steam / Wikipedia) into FRONT_COVERS_DIR
and update Game.cover paths.

Usage:
  FRONT_COVERS_DIR=../front/public/covers python manage.py fetch_game_covers
  python manage.py fetch_game_covers --game ps-control
"""
from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from django.core.management.base import BaseCommand
from django.conf import settings
from django.db import close_old_connections

from apps.catalog.models import Game

UA = (
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) '
    'AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)

# Safe aliases: same title / same year (or edition strip). Tried after exact title.
TITLE_ALIASES = {
    'ps-ea-fc-27': ['EA Sports FC 27', 'EA FC 27', 'FC 27'],
    'ps-f1-24-champions-edition': ['F1 24'],
    'ps-lords-of-the-fallen-standard-edition': ['Lords of the Fallen'],
    'ps-mafia-trilogy': ['Mafia Trilogy', 'Mafia Definitive Edition'],
    'ps-marvels-wolverine': ["Marvel's Wolverine", 'Wolverine'],
    'ps-sniper-elite-4-digital-deluxe-edition': ['Sniper Elite 4'],
    'ps-the-crew-motorfest-cross-gen-bundle': ['The Crew Motorfest'],
    'ps-top-spin-2k25': ['TopSpin 2K25', 'Top Spin 2K25'],
    'ps-until-down': ['Until Dawn'],
    # Combo / oddly-named catalog rows → the title their store art lives under
    'ps-crash-bandicoot-ctr': ['Crash Team Racing Nitro-Fueled'],
    'ps-ea-sports-fc26-standard-edition': ['EA Sports FC 26', 'FC 26'],
    'ps-far-cry-5-far-cry-new-dawn-complete': ['Far Cry 5'],
    'ps-mafia-trilogy-123': ['Mafia Trilogy'],
    'ps-game-call-of-duty-vanguard-standard-edition': ['Call of Duty Vanguard'],
    'ps-call-of-duty-modern-warfare-ii': [
        'Call of Duty Modern Warfare II',
        'Call of Duty: Modern Warfare II',
    ],
}

# Broad fallbacks only when they cannot change year/sequel.
# Never map 2K26→2K25, MW4→MW3, etc. — cover_titles_compatible would reject,
# but skipping wrong-year queries avoids sticky bad Steam/PS hits.
TITLE_FALLBACK_ALIASES: dict[str, list[str]] = {
    'ps-ea-family-bundle': ['EA Sports FC'],
}

# Words that describe an edition rather than the game itself. Walking backwards
# from a trailing "Edition" keeps version tokens (2K25, FC 27, III, 4) intact.
EDITION_WORDS = frozenset(
    {
        'standard', 'deluxe', 'digital', 'ultimate', 'plus', 'gold', 'premium',
        'complete', 'definitive', 'champions', 'legacy', 'vault', 'enhanced',
        'special', 'limited', 'collector', 'collectors', "collector's",
        'anniversary', 'all-star', 'allstar', 'hall', 'of', 'the', 'fame',
        'year', 'game', 'goty', 'elite', 'icon', 'founders', 'launch', 'day',
        'one', 'next', 'gen', 'cross-gen', 'crossgen', 'super', 'mvp',
        'director', 'directors', "director's", 'cut', 'starter', 'essential',
    }
)
_BUNDLE_PREFIX = frozenset(
    {
        'cross-gen', 'crossgen', 'family', 'deluxe', 'digital', 'standard',
        'ultimate', 'premium',
    }
)
_LETTER_WORD_RE = re.compile(r"^[A-Za-z'’&.\-]+$")


def strip_trailing_edition(raw: str) -> str:
    """Drop a trailing edition/bundle suffix, never the game name itself."""
    words = (raw or '').split()
    if len(words) < 2:
        return raw
    lowered = [w.lower().strip('-:,') for w in words]
    end = len(words)

    if lowered[-1] == 'edition':
        end -= 1
        dropped = 0
        while end > 1 and lowered[end - 1] in EDITION_WORDS:
            end -= 1
            dropped += 1
        # Unknown descriptor right before "Edition" (e.g. "Ninja Edition")
        if not dropped and end > 2 and _LETTER_WORD_RE.match(words[end - 1]):
            end -= 1
    elif lowered[-1] == 'bundle' and end > 2 and lowered[-2] in _BUNDLE_PREFIX:
        end -= 2
    elif lowered[-1] == 'goty':
        end -= 1
    else:
        return raw

    if end < 1:
        return raw
    return ' '.join(words[:end]).strip(' -:')


def search_titles_for(game) -> list[str]:
    """Ordered search queries: exact title first, year-changing fallbacks last."""
    titles: list[str] = []

    def _add(t: str) -> None:
        t = (t or '').strip()
        if t and t not in titles:
            titles.append(t)

    raw = (game.title or '').strip()
    _add(raw)
    cleaned = strip_trailing_edition(raw).strip(' -:')
    _add(cleaned)
    for t in TITLE_ALIASES.get(game.id, []):
        _add(t)
    # drop year suffixes like 2026 for broader search (after exact)
    no_year = re.sub(r'\s+20\d{2}\s*$', '', cleaned or raw).strip()
    _add(no_year)
    for t in TITLE_FALLBACK_ALIASES.get(game.id, []):
        _add(t)
    return titles


def http_get(url: str, timeout: int = 30) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': '*/*'})
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return res.read()


def http_get_json(url: str):
    return json.loads(http_get(url).decode('utf-8', errors='replace'))


def steam_cover_url(title: str) -> str | None:
    """Return ordered Steam cover candidates (tiny_image / appdetails / CDN).

    Kept for backward compatibility with older callers; new code should use
    apps.catalog.services_cover_fetch.resolve_steam_cover.
    """
    q = urllib.parse.quote(title)
    items = []
    tiny = ''
    try:
        data = http_get_json(
            'https://store.steampowered.com/api/storesearch/'
            f'?term={q}&l=english&cc=US'
        )
        items = list(data.get('items') or [])
    except Exception:
        items = []
    if not items:
        try:
            raw = http_get_json(f'https://steamcommunity.com/actions/SearchApps/{q}')
            items = [
                {'id': it.get('appid') or it.get('id'), 'name': it.get('name') or ''}
                for it in (raw or [])
            ]
        except Exception:
            items = []

    if not items:
        return None

    title_n = re.sub(r'[^a-z0-9]+', ' ', title.lower()).strip()
    best = None
    best_score = -1
    for it in items[:8]:
        name = it.get('name') or ''
        name_n = re.sub(r'[^a-z0-9]+', ' ', name.lower()).strip()
        score = 0
        if title_n and title_n in name_n:
            score += 10
        if name_n and name_n in title_n:
            score += 8
        overlap = len(set(title_n.split()) & set(name_n.split()))
        score += overlap
        if re.search(r'soundtrack|ost|dlc|trailer|demo|toolkit|bundle', name_n):
            score -= 6
        if score > best_score:
            best_score = score
            best = it
    if not best or best_score < 2:
        return None
    appid = best.get('appid') or best.get('id')
    if not appid:
        return None
    tiny = (best.get('tiny_image') or '').strip()
    urls = []
    if tiny:
        urls.append(tiny)
    try:
        details = http_get_json(
            f'https://store.steampowered.com/api/appdetails?appids={appid}&l=english'
        )
        info = ((details or {}).get(str(appid)) or {}).get('data') or {}
        for key in ('header_image', 'capsule_imagev5', 'capsule_image'):
            u = (info.get(key) or '').strip()
            if u:
                urls.append(u)
    except Exception:
        pass
    urls.extend(
        [
            f'https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/library_600x900.jpg',
            f'https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/library_600x900_2x.jpg',
            f'https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/header.jpg',
            f'https://cdn.cloudflare.steamstatic.com/steam/apps/{appid}/capsule_616x353.jpg',
        ]
    )
    # dedupe
    out = []
    seen = set()
    for u in urls:
        if u and u not in seen:
            seen.add(u)
            out.append(u)
    return out or None


def wikipedia_cover_urls(title: str) -> list[str]:
    variants = [
        title,
        title.replace(':', ''),
        title.replace("'", ''),
        title + ' (video game)',
    ]
    out: list[str] = []
    for v in variants:
        slug = urllib.parse.quote(v.replace(' ', '_'))
        try:
            data = http_get_json(
                f'https://en.wikipedia.org/api/rest_v1/page/summary/{slug}'
            )
        except Exception:
            continue
        thumb = (data.get('thumbnail') or {}).get('source')
        if thumb:
            out.append(re.sub(r'/\d+px-', '/600px-', thumb))
            out.append(thumb)
    return out


def download_image(url: str, dest: Path) -> bool:
    try:
        data = http_get(url, timeout=45)
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return False
    if len(data) < 2000:
        return False
    # basic content sniff
    if not (data[:3] == b'\xff\xd8\xff' or data[:8] == b'\x89PNG\r\n\x1a\n' or data[:4] == b'RIFF'):
        # allow webp/jpeg-ish from steam
        if b'JFIF' not in data[:32] and b'webp' not in data[:32].lower() and data[:2] != b'\xff\xd8':
            if not url.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
                return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    # normalize extension
    ext = '.jpg'
    if url.lower().endswith('.png') or data[:8] == b'\x89PNG\r\n\x1a\n':
        ext = '.png'
    elif url.lower().endswith('.webp') or b'WEBP' in data[:16]:
        ext = '.webp'
    final = dest.with_suffix(ext)
    final.write_bytes(data)
    if final != dest and dest.exists():
        dest.unlink(missing_ok=True)
    return True


class Command(BaseCommand):
    help = 'Fetch missing game covers into front/public/covers and update Game.cover'

    def add_arguments(self, parser):
        parser.add_argument('--game', type=str, help='Only one game id')
        parser.add_argument(
            '--dir',
            type=str,
            default='',
            help='Output directory for cover files (default FRONT_COVERS_DIR or ../front/public/covers)',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-download even if Game.cover is already set',
        )

    def handle(self, *args, **options):
        # .../repos/backend/apps/catalog/management/commands/this.py → repos/front/public/covers
        default_dir = Path(__file__).resolve().parents[5] / 'front' / 'public' / 'covers'
        covers_dir = Path(
            options.get('dir')
            or getattr(settings, 'FRONT_COVERS_DIR', '')
            or default_dir
        )
        covers_dir.mkdir(parents=True, exist_ok=True)
        self.stdout.write(f'Covers dir: {covers_dir}')

        qs = Game.objects.all().order_by('title')
        if options.get('game'):
            qs = qs.filter(id=options['game'])

        updated = 0
        skipped = 0
        failed = 0

        for game in qs:
            local_name = None
            if game.cover and not options['force']:
                # already has cover path — ensure file exists when relative
                if game.cover.startswith('/covers/'):
                    local_name = game.cover.split('/')[-1]
                    if (covers_dir / local_name).exists():
                        skipped += 1
                        continue
                elif game.cover.startswith('http'):
                    skipped += 1
                    continue

            self.stdout.write(f'→ {game.id} | {game.title}')
            candidates: list[tuple[str, str]] = []
            seen_urls: set[str] = set()
            for query in search_titles_for(game):
                steam_urls = steam_cover_url(query) or []
                if isinstance(steam_urls, str):
                    steam_urls = [steam_urls]
                for u in steam_urls:
                    if u not in seen_urls:
                        seen_urls.add(u)
                        candidates.append(('steam', u))
                for u in wikipedia_cover_urls(query):
                    if u not in seen_urls:
                        seen_urls.add(u)
                        candidates.append(('wikipedia', u))
                if candidates:
                    break

            if not candidates:
                self.stdout.write(self.style.WARNING('  no cover source'))
                failed += 1
                time.sleep(0.4)
                continue

            dest = covers_dir / f'{game.id}.jpg'
            ok = False
            source = ''
            used = ''
            for source, url in candidates:
                if download_image(url, dest):
                    ok = True
                    used = url
                    break
                time.sleep(0.2)
            if not ok:
                self.stdout.write(self.style.WARNING('  download failed for all sources'))
                failed += 1
                time.sleep(0.4)
                continue

            written = None
            for ext in ('.jpg', '.png', '.webp'):
                p = covers_dir / f'{game.id}{ext}'
                if p.exists():
                    written = p
                    break
            if not written:
                failed += 1
                continue

            rel = f'/covers/{written.name}'
            close_old_connections()
            if game.cover != rel:
                game.cover = rel
                try:
                    game.save(update_fields=['cover', 'updated_at'])
                except Exception:
                    close_old_connections()
                    game.save(update_fields=['cover', 'updated_at'])
            updated += 1
            self.stdout.write(self.style.SUCCESS(f'  ✓ {rel} via {source}'))
            time.sleep(0.45)

        self.stdout.write(
            self.style.SUCCESS(
                f'Done. updated={updated} skipped={skipped} failed={failed}'
            )
        )
