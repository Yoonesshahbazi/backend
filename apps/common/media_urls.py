"""Media URL patterns — filesystem only (S3 serves from bucket/CDN)."""
import time

from django.conf import settings
from django.http import Http404
from django.urls import re_path
from django.utils.http import http_date
from django.views.static import serve as django_serve

from apps.common.media_service import storage_kind


def cached_media_serve(request, path):
    """Serve local/volume media with long-cache headers for faster repeat loads."""
    if storage_kind() == 's3':
        raise Http404('Media is served from object storage')
    response = django_serve(request, path, document_root=settings.MEDIA_ROOT)
    # Long cache, but not immutable — filenames can be re-uploaded after redeploy.
    if response.status_code == 200:
        response['Cache-Control'] = 'public, max-age=604800'
        response['Expires'] = http_date(time.time() + 604800)
    return response


def media_urlpatterns():
    if storage_kind() == 's3':
        return []
    return [
        re_path(r'^media/(?P<path>.*)$', cached_media_serve),
    ]
