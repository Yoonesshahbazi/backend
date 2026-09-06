"""httpOnly auth cookies for SPA clients (user / admin / partner)."""
from __future__ import annotations

from urllib.parse import urlparse

from django.conf import settings

COOKIE_USER = 'cm_auth_user'
COOKIE_ADMIN = 'cm_auth_admin'
COOKIE_PARTNER = 'cm_auth_partner'

SCOPE_USER = 'user'
SCOPE_ADMIN = 'admin'
SCOPE_PARTNER = 'partner'

_COOKIE_BY_SCOPE = {
    SCOPE_USER: COOKIE_USER,
    SCOPE_ADMIN: COOKIE_ADMIN,
    SCOPE_PARTNER: COOKIE_PARTNER,
}


def scope_for_path(path: str) -> str:
    p = path or ''
    if '/api/v1/manage/' in p or p.startswith('/manage/'):
        return SCOPE_ADMIN
    if '/api/v1/partner/' in p or p.startswith('/partner/'):
        return SCOPE_PARTNER
    return SCOPE_USER


def cookie_name_for_scope(scope: str) -> str:
    return _COOKIE_BY_SCOPE.get(scope, COOKIE_USER)


def cookie_name_for_path(path: str) -> str:
    return cookie_name_for_scope(scope_for_path(path))


def _cookie_domain():
    """
    Optional shared parent domain for api.coremega.ir ↔ coremega.ir.
    Set AUTH_COOKIE_DOMAIN=.coremega.ir on the API when the browser calls
    https://api.coremega.ir directly (no Vercel /api proxy).
    """
    raw = (getattr(settings, 'AUTH_COOKIE_DOMAIN', None) or '').strip()
    return raw or None


def _cookie_flags() -> dict:
    # SameSite=Lax: first-party on coremega.ir (proxy) or *.coremega.ir (api subdomain).
    flags = {
        'httponly': True,
        'secure': not settings.DEBUG,
        'samesite': 'Lax',
        'path': '/',
        'max_age': 60 * 60 * 24 * 14,
    }
    domain = _cookie_domain()
    if domain:
        flags['domain'] = domain
    return flags


def set_auth_cookie(response, scope: str, token: str):
    name = cookie_name_for_scope(scope)
    response.set_cookie(name, token, **_cookie_flags())
    return response


def clear_auth_cookie(response, scope: str):
    name = cookie_name_for_scope(scope)
    flags = _cookie_flags()
    delete_kwargs = {
        'path': flags.get('path', '/'),
        'samesite': flags.get('samesite'),
    }
    if flags.get('domain'):
        delete_kwargs['domain'] = flags['domain']
    response.delete_cookie(name, **delete_kwargs)
    # delete_cookie on some Django versions ignores samesite/secure — set empty too
    empty = {
        'httponly': True,
        'secure': flags['secure'],
        'samesite': flags['samesite'],
        'path': flags['path'],
        'max_age': 0,
    }
    if flags.get('domain'):
        empty['domain'] = flags['domain']
    response.set_cookie(name, '', **empty)
    return response


def allowed_origins() -> set[str]:
    origins = set(getattr(settings, 'CORS_ALLOWED_ORIGINS', []) or [])
    for o in getattr(settings, 'CSRF_TRUSTED_ORIGINS', []) or []:
        origins.add(o.rstrip('/'))
    return {o.rstrip('/') for o in origins if o}


def is_debug_vite_origin(origin: str) -> bool:
    """Loopback / private LAN Vite (5173–5175) when DJANGO_DEBUG=1."""
    if not getattr(settings, 'DEBUG', False):
        return False
    origin = (origin or '').rstrip('/')
    if not origin:
        return False
    try:
        parsed = urlparse(origin)
    except Exception:
        return False
    if parsed.scheme != 'http':
        return False
    host = (parsed.hostname or '').lower()
    if parsed.port not in (5173, 5174, 5175):
        return False
    if host in ('localhost', '127.0.0.1', '::1'):
        return True
    parts = host.split('.')
    if len(parts) != 4:
        return False
    try:
        nums = [int(p) for p in parts]
    except ValueError:
        return False
    if any(n < 0 or n > 255 for n in nums):
        return False
    a, b = nums[0], nums[1]
    return (
        a == 10
        or a == 127
        or (a == 192 and b == 168)
        or (a == 198 and b in (18, 19))
        or (a == 100 and 64 <= b <= 127)
        or (a == 172 and 16 <= b <= 31)
    )


def request_origin_allowed(request) -> bool:
    """CSRF guard for cookie-based auth on cross-site SPAs."""
    origin = (request.META.get('HTTP_ORIGIN') or '').rstrip('/')
    if origin and origin in allowed_origins():
        return True
    if origin and is_debug_vite_origin(origin):
        return True
    referer = request.META.get('HTTP_REFERER') or ''
    if referer:
        try:
            parsed = urlparse(referer)
            ref_origin = f'{parsed.scheme}://{parsed.netloc}'.rstrip('/')
            if ref_origin in allowed_origins() or is_debug_vite_origin(ref_origin):
                return True
        except Exception:
            pass
    # Same-origin fetch via Vercel /api proxy often omits Origin on GET.
    sec_fetch_site = (request.META.get('HTTP_SEC_FETCH_SITE') or '').lower()
    if sec_fetch_site == 'same-origin':
        return True
    # Non-browser clients / same-origin without Origin header
    if not origin and not referer:
        return bool(settings.DEBUG)
    return False
