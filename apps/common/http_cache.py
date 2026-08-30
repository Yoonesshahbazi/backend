"""Shared Cache-Control for public, anonymous catalog/home GETs.

Lets an Iran-edge CDN (or Vercel s-maxage) reuse responses without
re-hitting Django on every homepage paint.
"""
from __future__ import annotations

# Browser short TTL; shared CDN longer; soft-stale while revalidating.
HOME_PUBLIC_CACHE = (
    'public, max-age=30, s-maxage=60, stale-while-revalidate=300'
)


def apply_public_cache(response, cache_control: str = HOME_PUBLIC_CACHE):
    """Set cache headers on a DRF/Django response (mutates and returns it)."""
    if response is None:
        return response
    response['Cache-Control'] = cache_control
    # Avoid serving a JSON body to an Accept mismatch from a shared cache.
    existing = response.get('Vary', '')
    parts = [p.strip() for p in existing.split(',') if p.strip()]
    if 'Accept' not in parts:
        parts.append('Accept')
    response['Vary'] = ', '.join(parts)
    return response


class PublicCacheMixin:
    """Attach HOME_PUBLIC_CACHE on successful GET responses."""

    public_cache_control = HOME_PUBLIC_CACHE

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        if (
            request.method == 'GET'
            and response is not None
            and 200 <= getattr(response, 'status_code', 500) < 400
        ):
            apply_public_cache(response, self.public_cache_control)
        return response
