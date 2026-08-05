"""Media URL patterns — filesystem only (S3 serves from bucket/CDN)."""
import re
import time

from django.conf import settings
from django.http import Http404
from django.urls import re_path
from django.utils.http import http_date
from django.views.static import serve as django_serve

from apps.common.media_service import storage_kind

# content-hash in filename → safe to cache forever (e.g. ps-foo-6349d95d5f.webp)
_HASHED_MEDIA = re.compile(r'-[a-f0-9]{8,}\.[a-z0-9]+$', re.I)


def cached_media_serve(request, path):
    """Serve local/volume media with long-cache headers for faster repeat loads."""
    if storage_kind() == 's3':
        raise Http404('Media is served from object storage')
    response = django_serve(request, path, document_root=settings.MEDIA_ROOT)
    if response.status_code == 200:
        if _HASHED_MEDIA.search(path or ''):
            # Fingerprinted uploads — immutable year-long cache (Lighthouse-friendly).
            max_age = 31536000
            response['Cache-Control'] = f'public, max-age={max_age}, immutable'
        else:
            # Re-uploadable paths — 30 days + SWR.
            max_age = 2592000
            response['Cache-Control'] = (
                f'public, max-age={max_age}, stale-while-revalidate=86400'
            )
        response['Expires'] = http_date(time.time() + max_age)
    return response


def media_urlpatterns():
    if storage_kind() == 's3':
        return []
    return [
        re_path(r'^media/(?P<path>.*)$', cached_media_serve),
    ]
