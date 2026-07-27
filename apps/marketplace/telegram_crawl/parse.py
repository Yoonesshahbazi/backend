"""Parse Telegram shop posts into structured game offers.

Supports:
1) Game Paradise style: title + Z2/Z3 lines with prices / ❌ and PS5/PS4 cues
2) Explicit Price lines: Price P 5 : 1200 T / Price X …
3) PSN Stars: Z1 5:700T / Z2 4:800T
4) Overlord Zone: ظرفیت 1/2/3 + dotted toman (149.000) + gen 4/5
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from apps.marketplace.telegram_crawl.fetch import TgPost

# Capacity markers
Z_RE = re.compile(r'(?:#\s*)?Z\s*([123۱۲۳])', re.I)

# Overlord Zone: ظرفیت 1 / ظرفیت 2 : / ظرفیت\n3
CAPACITY_WORD_RE = re.compile(r'ظرفیت')
CAPACITY_LINE_RE = re.compile(
    r'^ظرفیت\s*([123۱۲۳])?\s*:?\s*$',
)
CAPACITY_NEXT_RE = re.compile(r'^([123۱۲۳])\s*:?\s*$')
# Price fragments: 149.000 / 300 / .000 / 1.750.000
OVERLORD_PRICE_FRAG_RE = re.compile(r'^[.\d٬,]{1,20}$')
OVERLORD_GEN_RE = re.compile(r'^[45۴۵]$')
OVERLORD_EMOJI_ONLY_RE = re.compile(r'^[🔸🔹🔺🔻●○▪️◾️]+$')

# Format: Price P 5 : 1200 T   /   Price X : 900
PRICE_LINE_RE = re.compile(
    r'Price\s*([PXpхХ])\s*([45])?\s*[:：]?\s*([\d٬,\.]+)\s*T?',
    re.I,
)

# Game Paradise: Z2 … 2,189   or Z2 … ❌
# Capture capacity, trailing segment for platform + price
GP_LINE_RE = re.compile(
    r'Z\s*([123۱۲۳])\s*(.+)$',
    re.I,
)

# PSN Stars: Z1 5:700T  /  Z2 4:800T  (capacity, PS gen, price thousands)
PSN_LINE_RE = re.compile(
    r'Z\s*([123۱۲۳])\s*([45۴۵])\s*[:：]\s*([\d٬,\.]+)\s*T?',
    re.I,
)

NUM_RE = re.compile(r'([\d٬,\.]+)')
# Prefer multi-digit / thousands-style prices (avoid matching the "5" in PS5)
PRICE_NUM_RE = re.compile(r'([\d٬,]{3,}(?:\.[\d]+)?|\d{4,})')
OOS_RE = re.compile(r'[❌✕×]|ناموجود|ندارد|\bN/?A\b', re.I)

DIGIT_MAP = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

# Known Telegram custom emoji ids from gameparadise posts
PS5_EMOJI_IDS = frozenset({'5812144075037478393'})
PS4_EMOJI_IDS = frozenset({'5812116892189462540'})


@dataclass
class CapOffer:
    capacity: int  # 1/2/3
    price: Optional[int]  # toman, None if OOS
    in_stock: bool
    platform: str  # ps5 / ps4 / xbox / ''


@dataclass
class ParsedGamePost:
    title: str
    console: str  # playstation | xbox
    platforms: list[str] = field(default_factory=list)
    offers: list[CapOffer] = field(default_factory=list)
    photo_url: str = ''
    post_url: str = ''
    message_id: int = 0


def _norm_digits(s: str) -> str:
    return (s or '').translate(DIGIT_MAP)


def _z_to_cap(raw: str) -> int:
    d = _norm_digits(raw)
    return {1: 1, 2: 2, 3: 3, '1': 1, '2': 2, '3': 3}.get(d, 0) or int(d)


def parse_price_thousands(raw: str) -> Optional[int]:
    """'2,189' or '1200' → toman (×1000). Already-large numbers kept as-is."""
    s = _norm_digits(raw or '')
    s = s.replace('٬', '').replace(',', '').replace(' ', '').replace('T', '').replace('t', '')
    s = s.replace('.', '')
    if not s.isdigit():
        m = NUM_RE.search(_norm_digits(raw or ''))
        if not m:
            return None
        s = m.group(1).replace('٬', '').replace(',', '').replace('.', '')
    if not s.isdigit():
        return None
    n = int(s)
    if n <= 0:
        return None
    # Already full toman (catalog band)
    if n >= 80_000:
        return min(n, 25_000_000)
    # Short form in thousands
    toman = n * 1000
    if toman < 80_000 or toman > 25_000_000:
        return None
    return toman


def _detect_platform_from_segment(segment: str, html_segment: str = '') -> str:
    blob = f'{segment} {html_segment}'.lower()
    if any(eid in html_segment for eid in PS5_EMOJI_IDS):
        return 'ps5'
    if any(eid in html_segment for eid in PS4_EMOJI_IDS):
        return 'ps4'
    if re.search(r'\bps\s*5\b|پلی.?استیشن\s*۵|پلی.?۵', blob, re.I):
        return 'ps5'
    if re.search(r'\bps\s*4\b|پلی.?استیشن\s*۴|پلی.?۴', blob, re.I):
        return 'ps4'
    if re.search(r'\bxbox\b|ایکس.?باکس|\bx\b', blob, re.I):
        return 'xbox'
    # Dual pad emoji often marks both — leave empty
    return ''


def _is_capacity_or_price_meta_line(ln: str) -> bool:
    """Lines that are offer meta, not part of a game title."""
    if Z_RE.search(ln) or PRICE_LINE_RE.search(ln) or PSN_LINE_RE.search(ln):
        return True
    if CAPACITY_WORD_RE.search(ln):
        return True
    if CAPACITY_NEXT_RE.match(ln):
        return True
    if OVERLORD_GEN_RE.match(_norm_digits(ln)):
        return True
    if OVERLORD_EMOJI_ONLY_RE.match(ln):
        return True
    if OVERLORD_PRICE_FRAG_RE.match(ln) and re.search(r'\d', ln):
        return True
    return False


def _extract_title(text: str, html: str = '') -> str:
    lines = [ln.strip() for ln in (text or '').splitlines() if ln.strip()]
    # Game Paradise: title sits between ⚡ lines
    for i, ln in enumerate(lines):
        if ln == '⚡' and i + 1 < len(lines):
            cand = lines[i + 1].strip()
            if cand and cand != '⚡' and not Z_RE.search(cand) and len(cand) <= 120:
                if not re.match(r'^(تریلر|تصاویر|▶️|🎮)', cand):
                    return cand

    # Overlord Zone: title after ◾️
    for i, ln in enumerate(lines):
        if ln in ('◾️', '▪️', '◾') and i + 1 < len(lines):
            cand = lines[i + 1].strip()
            if (
                cand
                and not _is_capacity_or_price_meta_line(cand)
                and len(cand) <= 120
                and re.search(r'[A-Za-z]', cand)
            ):
                return cand

    # Prefer a real <b> title from HTML (skip single-emoji <b> wrappers)
    if html:
        for m in re.finditer(r'<b>(.*?)</b>', html, re.I | re.S):
            title = re.sub(r'<[^>]+>', '', m.group(1))
            title = re.sub(r'\s+', ' ', title).strip()
            if 2 <= len(title) <= 120 and not Z_RE.search(title) and not CAPACITY_WORD_RE.search(title):
                if re.search(r'[A-Za-z\u0600-\u06FF0-9]', title):
                    # Prefer Latin/game titles over Persian marketing slogans
                    if re.search(r'[A-Za-z]', title):
                        return title

    skip_prefix = re.compile(
        r'^(تخفیف|فروش ویژه|گیم پردایس|گامالوپ|پشتیبانی|قوانین|آدرس|جهت ارتباط|دارای|قابله|خریداری|'
        r'تحویل|اکانت.?قانونی|ریجن|سبک|حالت|امتیاز|حجم|نسخه|نرخ|اطلاعیه|ارتباط|'
        r'✅|🛡|❗️|🔸|🔹|🔺|🔻|🤔|🛍️|⚡|▶️|🎮|🚩|➡️|🔤|🟥|⭕️|🔵|✈️|🌀|😀|💠|⬜️|🌐|🌟|🎲|⚔️|🧶|📦|💬|📱|🔥|⚽️|🔗|📢|⚠️|📈)',
        re.I,
    )
    # Collect Latin title fragments (PSN Stars sometimes splits UFC / ® / 5 Deluxe…)
    latin_parts: list[str] = []
    for ln in lines:
        if _is_capacity_or_price_meta_line(ln):
            if latin_parts:
                break
            continue
        if skip_prefix.search(ln):
            continue
        if ln.startswith('#') or ln.startswith('http') or ln.startswith('www.'):
            continue
        if re.match(r'^__\(', ln) or re.match(r'^━+$', ln):
            continue
        if ln in ('تریلر', 'تصاویر', '®', '™'):
            if ln in ('®', '™') and latin_parts:
                continue
            continue
        if len(ln) < 1 or len(ln) > 120:
            continue
        clean = re.sub(r'^[\W_⚡🔥🎮🛍️✅▶️🚩➡️🔤💠◾️▪️]+', '', ln)
        clean = re.sub(r'[\W_⚡🔥🎮🛍️✅▶️🚩➡️🔤💠◾️▪️]+$', '', clean).strip()
        if not clean or Z_RE.search(clean) or CAPACITY_WORD_RE.search(clean):
            continue
        if re.search(r'[A-Za-z]', clean):
            latin_parts.append(clean)
            continue
        if not latin_parts and re.search(r'[\u0600-\u06FF0-9]', clean):
            # Persian-only title only if no Latin title found later — keep as fallback
            pass
    if latin_parts:
        title = ' '.join(latin_parts)
        title = re.sub(r'\s+', ' ', title).strip()
        # "UFC ® 5 Deluxe" → keep; strip trailing bare generation if orphaned oddly
        return title[:120]

    for ln in lines:
        if _is_capacity_or_price_meta_line(ln) or PRICE_LINE_RE.search(ln):
            continue
        if skip_prefix.search(ln):
            continue
        if ln.startswith('#') or ln.startswith('http') or ln.startswith('www.'):
            continue
        if len(ln) < 2 or len(ln) > 120:
            continue
        if ln in ('تریلر', 'تصاویر'):
            continue
        clean = re.sub(r'^[\W_⚡🔥🎮🛍️✅▶️🚩➡️🔤💠]+', '', ln)
        clean = re.sub(r'[\W_⚡🔥🎮🛍️✅▶️🚩➡️🔤💠]+$', '', clean).strip()
        if clean and not Z_RE.search(clean) and re.search(r'[A-Za-z\u0600-\u06FF0-9]', clean):
            return clean
    return ''


def _parse_psn_stars_format(text: str) -> list[CapOffer]:
    """Z1 5:700T / Z2 4:800T → capacity + ps4/ps5 + price."""
    offers: list[CapOffer] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        m = PSN_LINE_RE.search(line)
        if not m:
            continue
        cap = _z_to_cap(m.group(1))
        if cap not in (1, 2, 3):
            continue
        gen = _norm_digits(m.group(2))
        platform = 'ps5' if gen == '5' else 'ps4'
        if OOS_RE.search(line):
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
            continue
        price = parse_price_thousands(m.group(3))
        if price is None:
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
        else:
            offers.append(
                CapOffer(capacity=cap, price=price, in_stock=True, platform=platform)
            )
    return offers


def _parse_price_format(text: str) -> list[CapOffer]:
    offers: list[CapOffer] = []
    # Capacity from nearest preceding #Z / Z line
    current_cap = 0
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        zm = Z_RE.search(line)
        if zm and not PRICE_LINE_RE.search(line) and not PSN_LINE_RE.search(line):
            current_cap = _z_to_cap(zm.group(1))
            continue
        pm = PRICE_LINE_RE.search(line)
        if not pm:
            continue
        letter, gen, price_raw = pm.group(1), pm.group(2), pm.group(3)
        letter = letter.upper()
        if letter in ('X', 'Х', 'х'):
            platform = 'xbox'
            console_hint = 'xbox'
        else:
            console_hint = 'playstation'
            platform = 'ps5' if (gen or '5') == '5' else 'ps4'
        cap = current_cap or 2  # default mid capacity if missing
        if OOS_RE.search(line) and not NUM_RE.search(price_raw):
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
            continue
        price = parse_price_thousands(price_raw)
        if price is None:
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
        else:
            offers.append(
                CapOffer(capacity=cap, price=price, in_stock=True, platform=platform)
            )
        _ = console_hint
    return offers


def _html_segments_by_z(html: str) -> list[tuple[int, str]]:
    """Return [(capacity, html_chunk), ...] in document order for Z1/Z2/Z3 markers."""
    if not html:
        return []
    matches = list(re.finditer(r'Z\s*([123])', html, re.I))
    out: list[tuple[int, str]] = []
    for idx, m in enumerate(matches):
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(html)
        try:
            cap = int(m.group(1))
        except ValueError:
            continue
        out.append((cap, html[start:end]))
    return out


def _parse_gp_format(text: str, html: str = '') -> list[CapOffer]:
    """Parse Game Paradise style — price may be on the same line or following lines.

    Example (multiline):
      Z2
      🎮
      ➡️
      2,189
    """
    offers: list[CapOffer] = []
    text_lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    html_segments = _html_segments_by_z(html or '')
    html_idx = 0

    i = 0
    while i < len(text_lines):
        line = text_lines[i]
        zm = Z_RE.search(line)
        if not zm:
            i += 1
            continue
        # Prefer capacity marker that is the main token on the line
        if not re.fullmatch(r'(?:#\s*)?Z\s*[123۱۲۳]\s*', line, re.I) and not GP_LINE_RE.search(
            line
        ):
            i += 1
            continue
        cap = _z_to_cap(zm.group(1))
        if cap not in (1, 2, 3):
            i += 1
            continue

        # Collect following lines until next Z* capacity or footer markers
        block_lines = [line]
        j = i + 1
        while j < len(text_lines):
            nxt = text_lines[j]
            if Z_RE.search(nxt) and re.search(r'(?:#\s*)?Z\s*[123۱۲۳]', nxt, re.I):
                if re.fullmatch(r'(?:#\s*)?Z\s*[123۱۲۳]\s*', nxt, re.I) or GP_LINE_RE.search(
                    nxt
                ):
                    break
            if re.match(
                r'^(دارای|قوانین|آدرس|جهت ارتباط|تخفیف|🔺|🟥|🛡|❗️|🔸)',
                nxt,
            ):
                break
            block_lines.append(nxt)
            if OOS_RE.search(nxt) or PRICE_NUM_RE.search(_norm_digits(nxt)):
                if len(block_lines) >= 4:
                    break
            j += 1
            if len(block_lines) >= 8:
                break

        block = ' '.join(block_lines)
        html_seg = ''
        while html_idx < len(html_segments):
            seg_cap, seg_html = html_segments[html_idx]
            html_idx += 1
            if seg_cap == cap:
                html_seg = seg_html
                break
        platform = _detect_platform_from_segment(block, html_seg)
        same = GP_LINE_RE.search(line)
        rest = same.group(2) if same else ' '.join(block_lines[1:])
        norm_rest = _norm_digits(rest)

        if OOS_RE.search(rest) and not PRICE_NUM_RE.search(norm_rest):
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
            i = j
            continue

        price = None
        for nm in PRICE_NUM_RE.finditer(norm_rest):
            price = parse_price_thousands(nm.group(1))
            if price is not None:
                break
        if price is None:
            for nm in NUM_RE.finditer(norm_rest):
                cand = parse_price_thousands(nm.group(1))
                if cand is not None:
                    price = cand
                    break
        if price is None:
            offers.append(
                CapOffer(capacity=cap, price=None, in_stock=False, platform=platform)
            )
        else:
            offers.append(
                CapOffer(capacity=cap, price=price, in_stock=True, platform=platform)
            )
        i = j
    return offers


def _parse_overlord_format(text: str) -> list[CapOffer]:
    """Overlord Zone: ظرفیت N + dotted toman + PS gen 4/5 on following lines.

    Examples:
      ظرفیت 1
      🔸
      149.000
      🔸
      4

      ظرفیت 2 :
      🔸
      530
      .000
      🔸
      4

      ظرفیت
      3
      🔺
      249.000
      🔺
      5
    """
    if not CAPACITY_WORD_RE.search(text or ''):
        return []

    lines = [ln.strip() for ln in (text or '').splitlines() if ln.strip()]
    offers: list[CapOffer] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        cm = CAPACITY_LINE_RE.match(line)
        if not cm:
            i += 1
            continue

        cap_raw = cm.group(1)
        j = i + 1
        if not cap_raw and j < len(lines) and CAPACITY_NEXT_RE.match(lines[j]):
            cap_raw = CAPACITY_NEXT_RE.match(lines[j]).group(1)
            j += 1
        if not cap_raw:
            i += 1
            continue
        cap = _z_to_cap(cap_raw)
        if cap not in (1, 2, 3):
            i += 1
            continue

        price_frags: list[str] = []
        platform = ''
        while j < len(lines):
            nxt = lines[j]
            if CAPACITY_LINE_RE.match(nxt) or CAPACITY_WORD_RE.match(nxt):
                break
            if nxt.startswith('💬') or nxt.startswith('@') or 'پشتیبانی' in nxt:
                break
            if re.match(r'^━+$', nxt):
                break
            if OVERLORD_EMOJI_ONLY_RE.match(nxt):
                j += 1
                continue
            norm = _norm_digits(nxt)
            if OVERLORD_GEN_RE.match(norm):
                platform = 'ps5' if norm == '5' else 'ps4'
                j += 1
                break
            if OOS_RE.search(nxt) and not re.search(r'\d', nxt):
                offers.append(
                    CapOffer(capacity=cap, price=None, in_stock=False, platform=platform or 'ps5')
                )
                price_frags = []
                platform = ''
                j += 1
                break
            if OVERLORD_PRICE_FRAG_RE.match(nxt) and re.search(r'\d|\.', nxt):
                # Includes split forms: "1" + ".750.000", "300" + ".000"
                price_frags.append(nxt)
                j += 1
                continue
            # Unknown content after starting price block → stop this offer
            if price_frags or platform:
                break
            j += 1
            if j - i > 12:
                break

        if price_frags:
            joined = ''.join(price_frags)
            # "300" + ".000" → "300.000"; "1" + ".750.000" → "1.750.000"
            price = parse_price_thousands(joined)
            if price is None:
                offers.append(
                    CapOffer(
                        capacity=cap,
                        price=None,
                        in_stock=False,
                        platform=platform or 'ps5',
                    )
                )
            else:
                offers.append(
                    CapOffer(
                        capacity=cap,
                        price=price,
                        in_stock=True,
                        platform=platform or 'ps5',
                    )
                )
        i = max(j, i + 1)
    return offers


def _collapse_offers(offers: list[CapOffer]) -> tuple[str, list[str], list[CapOffer]]:
    """Prefer PS5 > PS4 > xbox per capacity; merge platforms list."""
    if not offers:
        return 'playstation', [], []

    has_xbox = any(o.platform == 'xbox' for o in offers)
    has_ps = any(o.platform in ('ps5', 'ps4', '') for o in offers)
    console = 'xbox' if has_xbox and not has_ps else 'playstation'

    platforms: list[str] = []
    for o in offers:
        if o.platform and o.platform not in platforms:
            platforms.append(o.platform)
    if console == 'playstation' and not platforms:
        platforms = ['ps5']
    if console == 'xbox' and not platforms:
        platforms = ['xbox']

    by_cap: dict[int, list[CapOffer]] = {}
    for o in offers:
        by_cap.setdefault(o.capacity, []).append(o)

    rank = {'ps5': 0, 'ps4': 1, 'xbox': 2, '': 3}
    collapsed: list[CapOffer] = []
    for cap, group in sorted(by_cap.items()):
        # Prefer in-stock, then platform rank, then lower price
        group_sorted = sorted(
            group,
            key=lambda o: (
                0 if o.in_stock else 1,
                rank.get(o.platform, 9),
                o.price if o.price is not None else 10**12,
            ),
        )
        best = group_sorted[0]
        collapsed.append(best)
    return console, platforms, collapsed


def is_game_account_post(text: str) -> bool:
    if not text:
        return False
    has_z = bool(Z_RE.search(text))
    has_price_line = bool(PRICE_LINE_RE.search(text))
    has_psn = bool(PSN_LINE_RE.search(text))
    has_capacity = bool(CAPACITY_WORD_RE.search(text))
    has_num = bool(NUM_RE.search(_norm_digits(text)))
    has_oos = bool(OOS_RE.search(text))
    if not has_z and not has_price_line and not has_psn and not has_capacity:
        return False
    return has_price_line or has_psn or has_num or has_oos or has_capacity


def parse_game_post(post: TgPost) -> Optional[ParsedGamePost]:
    text = post.text or ''
    if not is_game_account_post(text):
        return None

    title = _extract_title(text, post.html)
    if not title:
        return None

    offers = _parse_psn_stars_format(text)
    if not offers:
        offers = _parse_price_format(text)
    if not offers:
        offers = _parse_gp_format(text, post.html)
    if not offers:
        offers = _parse_overlord_format(text)
    if not offers:
        return None

    console, platforms, collapsed = _collapse_offers(offers)
    if not collapsed:
        return None

    return ParsedGamePost(
        title=title,
        console=console,
        platforms=platforms,
        offers=collapsed,
        photo_url=post.photo_url,
        post_url=post.post_url,
        message_id=post.message_id,
    )
