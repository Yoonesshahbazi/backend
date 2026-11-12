"""Public collect + staff summary for first-party site analytics."""

from __future__ import annotations

from rest_framework import permissions, status, views
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle

from apps.common.models import AnalyticsExcludedIp, SiteVisit
from apps.common.permissions import IsStaffUser
from apps.common.site_analytics import (
    build_store_engagement,
    build_summary,
    classify_source,
    client_ip,
    device_from_ua,
    geo_from_headers,
    hash_ip,
    is_bot,
    is_internal_ip,
    normalize_path,
    normalize_visitor_key,
)
from apps.marketplace.models import OutboundClick


class AnalyticsCollectView(views.APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'analytics'

    def post(self, request):
        ua = request.META.get('HTTP_USER_AGENT') or ''
        if is_bot(ua):
            return Response(status=status.HTTP_204_NO_CONTENT)

        path = normalize_path(
            request.data.get('path') or request.data.get('pagePath') or '/'
        )
        referrer = str(
            request.data.get('referrer') or request.data.get('pageReferrer') or ''
        )[:500]
        utm_source = str(request.data.get('utmSource') or request.data.get('utm_source') or '')
        utm_medium = str(request.data.get('utmMedium') or request.data.get('utm_medium') or '')
        visitor_key = normalize_visitor_key(
            request.data.get('visitorKey') or request.data.get('visitor_key') or ''
        )
        if not visitor_key:
            return Response({'detail': 'visitorKey لازم است'}, status=status.HTTP_400_BAD_REQUEST)

        marked_internal = bool(
            request.data.get('internal') or request.data.get('isInternal')
        )
        ip = client_ip(request)
        internal = marked_internal or is_internal_ip(ip)
        city, country = geo_from_headers(request)
        is_new = not SiteVisit.objects.filter(visitor_key=visitor_key).exists()
        SiteVisit.objects.create(
            path=path,
            referrer=referrer,
            source=classify_source(referrer, utm_source, utm_medium),
            visitor_key=visitor_key,
            is_new_visitor=is_new,
            device=device_from_ua(ua),
            city=city,
            country=country,
            ip_hash=hash_ip(ip),
            is_internal=internal,
        )
        return Response(status=status.HTTP_204_NO_CONTENT)


class AnalyticsSummaryView(views.APIView):
    permission_classes = [IsStaffUser]

    def get(self, request):
        try:
            days = int(request.query_params.get('days') or 30)
        except (TypeError, ValueError):
            days = 30
        google_raw = str(request.query_params.get('googleOnly') or request.query_params.get('google_only') or '')
        google_only = google_raw.lower() in {'1', 'true', 'yes'}
        payload = build_summary(days=days, google_only=google_only)
        payload['engagement'] = build_store_engagement()
        return Response(payload)


class AnalyticsExcludeMyIpView(views.APIView):
    permission_classes = [IsStaffUser]

    def post(self, request):
        ip = client_ip(request)
        if not ip:
            return Response({'detail': 'IP تشخیص داده نشد'}, status=status.HTTP_400_BAD_REQUEST)
        obj, created = AnalyticsExcludedIp.objects.get_or_create(
            ip=ip,
            defaults={'label': (request.user.username or 'admin')[:80]},
        )
        marked = 0
        marked_clicks = 0
        digest = hash_ip(ip)
        if digest:
            visits = SiteVisit.objects.filter(ip_hash=digest)
            marked = visits.filter(is_internal=False).update(is_internal=True)
            keys = [key for key in visits.values_list('visitor_key', flat=True) if key]
            if keys:
                marked_clicks = OutboundClick.objects.filter(
                    visitor_key__in=keys,
                    is_internal=False,
                ).update(is_internal=True)
        return Response(
            {
                'ip': obj.ip,
                'created': created,
                'marked_visits': marked,
                'marked_clicks': marked_clicks,
                'message': f'IP {obj.ip} از آمار بازدید حذف شد.',
            }
        )
