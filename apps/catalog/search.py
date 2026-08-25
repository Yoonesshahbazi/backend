"""Game catalog text search: normalize query, match, relevance rank."""
from __future__ import annotations

import re
import unicodedata

from django.db.models import Case, F, IntegerField, Q, Value, When

from apps.catalog.hubs import GTA6_GAME_IDS, GTA6_PRIMARY_ID, is_gta6_search_query
from apps.catalog.ordering import annotate_catalog_sort

# Persian / Arabic-Indic → ASCII digits
_DIGIT_MAP = str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩', '01234567890123456789')

# Common gaming aliases (query → extra OR terms)
_SEARCH_ALIASES: dict[str, list[str]] = {
    'فیفا': ['fc', 'fifa', 'ea fc', 'ea sports fc'],
    'فيفا': ['fc', 'fifa', 'ea fc'],
    'اف سی': ['fc', 'fifa', 'ea fc'],
    'افسي': ['fc', 'fifa'],
    'fc': ['fifa', 'فیفا', 'ea fc'],
    'fifa': ['fc', 'فیفا', 'ea fc'],
    'fc27': ['fc 27', 'fifa 27', 'فیفا'],
    'fifa27': ['fc 27', 'fifa 27', 'فیفا'],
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
    'god of war': ['گاد آف وار'],
    'گاد آف وار': ['god of war'],
}


def normalize_search_query(raw: str = '') -> str:
    """Fold digits/letters so فارسی/English queries hit catalog titles."""
    s = unicodedata.normalize('NFKC', str(raw or '')).strip()
    if not s:
        return ''
    s = s.translate(_DIGIT_MAP)
    # Arabic yeh/kaf → Persian
    s = s.replace('ي', 'ی').replace('ك', 'ک')
    # Collapse punctuation to spaces (keep letters/digits)
    s = re.sub(r'[^\w\u0600-\u06ff]+', ' ', s, flags=re.UNICODE)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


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


def _alias_terms(q: str) -> list[str]:
    key = q.lower()
    out: list[str] = []
    for base in _digit_variants(q):
        out.append(base)
        low = base.lower()
        for alias, extras in _SEARCH_ALIASES.items():
            if alias == low or alias in low or low in alias:
                out.append(alias)
                out.extend(extras)
    # Dedupe preserving order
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


def _token_match_q(token: str) -> Q:
    variants = _alias_terms(token)
    q_obj = Q()
    for v in variants:
        q_obj |= (
            Q(title__icontains=v)
            | Q(title_fa__icontains=v)
            | Q(id__icontains=v)
        )
    return q_obj


def search_games_queryset(qs, raw_q: str, *, store_kind: str | None = None):
    """
    Filter + relevance order for Game search.

    Relevance:
      0 exact title/title_fa (case-insensitive via iexact on normalized compare done in SQL with iexact of raw variants)
      1 prefix match
      2 contains
    then catalog stock/price.
    """
    q = normalize_search_query(raw_q)
    if not q:
        return qs.none()

    tokens = [t for t in q.split(' ') if len(t) >= 1]
    if not tokens:
        return qs.none()

    # AND across tokens (each token may expand to aliases via OR)
    match = Q()
    for tok in tokens:
        match &= _token_match_q(tok)

    # Also allow full-phrase contains (helps "ea sports fc 25")
    phrase_variants = _alias_terms(q)
    phrase_q = Q()
    for v in phrase_variants:
        phrase_q |= (
            Q(title__icontains=v)
            | Q(title_fa__icontains=v)
            | Q(id__icontains=v)
        )
    match |= phrase_q

    qs = qs.filter(match).distinct()

    if is_gta6_search_query(raw_q):
        qs = qs.filter(id=GTA6_PRIMARY_ID)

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
    if is_gta6_search_query(raw_q):
        when_gta6.append(When(id=GTA6_PRIMARY_ID, then=Value(-2)))
        when_gta6.append(When(id__in=list(GTA6_GAME_IDS), then=Value(-1)))

    qs = annotate_catalog_sort(qs, store_kind=store_kind).annotate(
        relevance=Case(
            *when_gta6,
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
