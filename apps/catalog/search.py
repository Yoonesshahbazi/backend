"""Game catalog text search: normalize query, match, relevance rank."""
from __future__ import annotations

import re
import unicodedata

from django.db.models import Case, F, IntegerField, Q, Value, When

from apps.catalog.hubs import (
    FC27_PRIMARY_ID,
    GTA6_GAME_IDS,
    GTA6_PRIMARY_ID,
    is_fc27_search_query,
    is_gta6_search_query,
)
from apps.catalog.ordering import annotate_catalog_sort
from apps.marketplace.scraper.matching import (
    extract_version_fingerprint,
    version_mismatch,
)

# Persian / Arabic-Indic → ASCII digits
_DIGIT_MAP = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

# Common gaming aliases (query token → extra OR terms)
_SEARCH_ALIASES: dict[str, list[str]] = {
    'فیفا': ['fc', 'fifa', 'ea fc', 'ea sports fc'],
    'فيفا': ['fc', 'fifa', 'ea fc'],
    'اف سی': ['fc', 'fifa', 'ea fc'],
    'افسي': ['fc', 'fifa'],
    'fc': ['fifa', 'فیفا', 'ea fc'],
    'fifa': ['fc', 'فیفا', 'ea fc'],
    'gta': ['grand theft auto', 'جی تی ای'],
    'جی تی ای': ['gta', 'grand theft auto'],
    'اسپایدرمن': ['spider-man', 'spiderman', 'spider man'],
    'اسپایدر من': ['spider-man', 'spiderman'],
    'spiderman': ['spider-man', 'spider man', 'اسپایدرمن'],
    'spider man': ['spider-man', 'spiderman', 'اسپایدرمن'],
    'کال آف دیوتی': ['call of duty', 'cod'],
    'کالاف': ['call of duty', 'cod'],
    'cod': ['call of duty'],
    'فاینال فانتزی': ['final fantasy'],
    'god of war': ['گاد آف وار', 'خدای جنگ'],
    'گاد آف وار': ['god of war', 'خدای جنگ'],
    'gow': ['god of war', 'گاد آف وار', 'خدای جنگ'],
    'rdr': ['red dead', 'red dead redemption', 'رد دد'],
    'رددد': ['red dead', 'rdr'],
    'رد دد': ['red dead', 'rdr'],
    'tlou': ['last of us', 'the last of us', 'آخرین بازمانده'],
    'witcher': ['ویچر', 'the witcher'],
    'ویچر': ['witcher', 'the witcher'],
}

# Fold multi-word Persian/English phrases before tokenization.
_PHRASE_FOLD: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r'جی[\s\u200c]*تی[\s\u200c]*ای', re.I), 'gta'),
    (re.compile(r'grand\s+theft\s+auto', re.I), 'gta'),
    (re.compile(r'call\s+of\s+duty', re.I), 'cod'),
    (re.compile(r'ea\s+sports\s+fc', re.I), 'fc'),
    (re.compile(r'red\s+dead(?:\s+redemption)?', re.I), 'rdr'),
    (re.compile(r'رد\s*دد', re.I), 'rdr'),
    (re.compile(r'the\s+last\s+of\s+us', re.I), 'tlou'),
    (re.compile(r'last\s+of\s+us', re.I), 'tlou'),
    (re.compile(r'آخرین\s+بازمانده(?:\s+از\s+ما)?', re.I), 'tlou'),
    (re.compile(r'god\s+of\s+war', re.I), 'gow'),
    (re.compile(r'خدای\s+جنگ', re.I), 'gow'),
    (re.compile(r'گاد\s+آف\s+وار', re.I), 'gow'),
    (re.compile(r'اسپایدر\s*من', re.I), 'spiderman'),
    (re.compile(r'اف\s*سی', re.I), 'fc'),
]

_GLUED_FRANCHISE = re.compile(
    r'^(gta|gtavi|fifa|fc|cod|rdr|tlou|gow|bo|mw)(\d{1,2})$',
    re.I,
)
_GLUED_2K = re.compile(r'^(nba|wwe)?2k(\d{2})$', re.I)
_ROMAN_TOKEN = frozenset(
    {'i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x'}
)


def normalize_search_query(raw: str = '') -> str:
    """Fold digits/letters so فارسی/English queries hit catalog titles."""
    s = unicodedata.normalize('NFKC', str(raw or '')).strip()
    if not s:
        return ''
    s = s.replace('\u200c', ' ').replace('\u200d', '')
    s = s.translate(_DIGIT_MAP)
    # Arabic yeh/kaf → Persian
    s = s.replace('ي', 'ی').replace('ك', 'ک')
    # Collapse punctuation to spaces (keep letters/digits)
    s = re.sub(r'[^\w\u0600-\u06ff]+', ' ', s, flags=re.UNICODE)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def prepare_search_query(raw: str = '') -> str:
    """Normalize + fold phrases + split gta5/fc27 so version stays a token."""
    s = normalize_search_query(raw)
    if not s:
        return ''
    for pat, canon in _PHRASE_FOLD:
        s = pat.sub(canon, s)
    s = re.sub(r'\s+', ' ', s).strip()
    parts: list[str] = []
    for tok in s.split(' '):
        parts.extend(_split_glued_token(tok))
    return ' '.join(t for t in parts if t)


def _split_glued_token(token: str) -> list[str]:
    m = _GLUED_FRANCHISE.match(token)
    if m:
        brand, num = m.group(1).lower(), m.group(2)
        if brand == 'gtavi':
            return ['gta', '6']
        return [brand, num]
    m = _GLUED_2K.match(token)
    if m:
        brand, year = (m.group(1) or 'nba').lower(), m.group(2)
        return [brand, f'2k{year}']
    return [token]


_FA_DIGITS = '۰۱۲۳۴۵۶۷۸۹'


def _digit_variants(token: str) -> list[str]:
    """Emit ASCII + Persian digit spellings for a token."""
    ascii_t = token.translate(_DIGIT_MAP)
    fa_t = ''.join(
        _FA_DIGITS[int(ch)] if ch.isdigit() else ch for ch in ascii_t
    )
    out = [token]
    if ascii_t != token:
        out.append(ascii_t)
    if fa_t != token and fa_t != ascii_t:
        out.append(fa_t)
    return out


def _alias_hits(alias: str, token: str) -> bool:
    """Whole-token alias match — 'gta' must not fire inside 'gta5' leftovers."""
    a = alias.lower().strip()
    t = token.lower().strip()
    if not a or not t:
        return False
    if a == t:
        return True
    if ' ' in a and a in t:
        return True
    return False


def _alias_terms(q: str) -> list[str]:
    out: list[str] = []
    for base in _digit_variants(q):
        out.append(base)
        low = base.lower()
        for alias, extras in _SEARCH_ALIASES.items():
            if _alias_hits(alias, low):
                out.append(alias)
                out.extend(extras)
    seen: set[str] = set()
    uniq: list[str] = []
    for t in out:
        t = (t or '').strip()
        if not t:
            continue
        low = t.lower()
        if low in seen:
            continue
        seen.add(low)
        uniq.append(t)
    return uniq[:16]


def _is_version_token(token: str) -> bool:
    t = (token or '').strip().lower()
    if not t:
        return False
    if t.isdigit():
        return True
    if t in _ROMAN_TOKEN:
        return True
    if re.fullmatch(r'2k\d{2}', t):
        return True
    return False


def _query_is_versioned(q: str) -> bool:
    fp = extract_version_fingerprint(q)
    if not fp.get('editions'):
        return False
    if fp.get('numbers') or fp.get('sports_years'):
        return True
    return any(fp.get('edition_nums') or {}.values())


def _token_match_q(token: str) -> Q:
    variants = _alias_terms(token)
    q_obj = Q()
    for v in variants:
        low = v.lower()
        if low == 'fc':
            # «fc» must not match UFC (substring false positive).
            q_obj |= (
                Q(title__iregex=r'(?i)(?<![a-z])fc(?![a-z])')
                | Q(title_fa__icontains='اف سی')
                | Q(title_fa__icontains='فیفا')
                | Q(id__icontains='ea-fc')
                | Q(id__icontains='fc-27')
                | Q(id__icontains='fc27')
            )
            continue
        q_obj |= (
            Q(title__icontains=v)
            | Q(title_fa__icontains=v)
            | Q(id__icontains=v)
        )
    return q_obj


def _keep_versioned_hit(game_id: str, title: str, title_fa: str, query: str) -> bool:
    blob = ' '.join(part for part in (title, title_fa, game_id) if part)
    return version_mismatch(blob, query) is None


def search_games_queryset(qs, raw_q: str, *, store_kind: str | None = None):
    """
    Filter + relevance order for Game search.

    Relevance:
      0 exact title/title_fa
      1 prefix match
      2 contains
    then catalog stock/price.

    Sequel years stay strict: GTA 5 ≠ GTA 6, FC 25 ≠ FC 27.
    """
    q = prepare_search_query(raw_q)
    if not q:
        return qs.none()

    tokens = [t for t in q.split(' ') if t]
    # Drop 1-letter noise from "Marvel's" → "Marvel s …" except digits.
    tokens = [t for t in tokens if len(t) > 1 or t.isdigit()]
    if not tokens:
        return qs.none()

    franchise_tokens = [t for t in tokens if not _is_version_token(t)]
    match_tokens = franchise_tokens or tokens

    match = Q()
    for tok in match_tokens:
        match &= _token_match_q(tok)

    # Typed phrase as-is (does not expand aliases that would drop the year).
    raw_norm = normalize_search_query(raw_q)
    phrase_q = Q()
    for v in {q, raw_norm} - {''}:
        phrase_q |= (
            Q(title__icontains=v)
            | Q(title_fa__icontains=v)
            | Q(id__icontains=v)
        )
    match |= phrase_q

    qs = qs.filter(match).distinct()

    if _query_is_versioned(q) or _query_is_versioned(raw_norm):
        version_q = q if _query_is_versioned(q) else raw_norm
        keep_ids = [
            gid
            for gid, title, title_fa in qs.values_list('id', 'title', 'title_fa')
            if _keep_versioned_hit(gid, title, title_fa, version_q)
        ]
        qs = qs.filter(id__in=keep_ids)

    if is_gta6_search_query(raw_q) or is_gta6_search_query(q):
        qs = qs.filter(id=GTA6_PRIMARY_ID)

    if is_fc27_search_query(raw_q) or is_fc27_search_query(q):
        qs = qs.filter(id=FC27_PRIMARY_ID)

    # Relevance: prefer exact / prefix on primary query (ASCII-folded)
    primary = tokens[0] if len(tokens) == 1 else q
    exacts = _alias_terms(primary)
    when_exact = []
    when_prefix = []
    for v in exacts:
        when_exact.append(When(title__iexact=v, then=Value(0)))
        when_exact.append(When(title_fa__iexact=v, then=Value(0)))
        when_exact.append(When(id__iexact=v, then=Value(0)))
        when_prefix.append(When(title__istartswith=v, then=Value(1)))
        when_prefix.append(When(title_fa__istartswith=v, then=Value(1)))
        when_prefix.append(When(id__istartswith=v, then=Value(1)))

    when_gta6 = []
    if is_gta6_search_query(raw_q) or is_gta6_search_query(q):
        when_gta6.append(When(id=GTA6_PRIMARY_ID, then=Value(-2)))
        when_gta6.append(When(id__in=list(GTA6_GAME_IDS), then=Value(-1)))

    when_fc27 = []
    if is_fc27_search_query(raw_q) or is_fc27_search_query(q):
        when_fc27.append(When(id=FC27_PRIMARY_ID, then=Value(-2)))

    qs = annotate_catalog_sort(qs, store_kind=store_kind).annotate(
        relevance=Case(
            *when_gta6,
            *when_fc27,
            *when_exact,
            *when_prefix,
            default=Value(2),
            output_field=IntegerField(),
        )
    )
    return qs.order_by(
        'relevance',
        'has_stock',
        F('min_price').asc(nulls_last=True),
        'title',
    )
