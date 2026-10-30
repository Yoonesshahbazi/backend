"""Token auth: Authorization header (API) or httpOnly cookie (SPA)."""
from __future__ import annotations

from rest_framework.authentication import TokenAuthentication, get_authorization_header
from rest_framework.exceptions import AuthenticationFailed

from apps.common.auth_cookies import cookie_name_for_path, request_origin_allowed

_JUNK_TOKEN_KEYS = frozenset({'null', 'undefined', 'none', 'false'})


def _usable_bearer_token(header: str) -> str:
    """Return a real Token key, or '' for empty/malformed leftover SPA headers."""
    parts = header.split() if header.strip() else []
    if not parts or parts[0].lower() != 'token' or len(parts) != 2:
        return ''
    key = parts[1].strip()
    if not key or key.lower() in _JUNK_TOKEN_KEYS:
        return ''
    return key


class CookieTokenAuthentication(TokenAuthentication):
    """
    1) Standard `Authorization: Token …` (server-to-server / legacy)
    2) httpOnly cookie scoped by path (user / manage / partner)

    Cookie auth requires an allowed Origin/Referer to mitigate CSRF.
    Empty leftover `Authorization: Token` from old SPAs is ignored so login
    can still use username/password.
    """

    def authenticate(self, request):
        header = get_authorization_header(request).decode('utf-8', errors='ignore')
        if _usable_bearer_token(header):
            return super().authenticate(request)

        raw = request.COOKIES.get(cookie_name_for_path(request.path))
        if not raw:
            return None
        if not request_origin_allowed(request):
            raise AuthenticationFailed('Origin not allowed for cookie auth')
        return self.authenticate_credentials(raw)


class OptionalTokenAuthentication(TokenAuthentication):
    """Like TokenAuthentication but invalid/missing tokens do not 401."""

    def authenticate(self, request):
        header = get_authorization_header(request)
        if not header:
            raw = request.COOKIES.get(cookie_name_for_path(request.path))
            if not raw:
                return None
            try:
                return self.authenticate_credentials(raw)
            except AuthenticationFailed:
                return None
        try:
            return super().authenticate(request)
        except AuthenticationFailed:
            return None
