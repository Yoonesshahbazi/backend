"""Public Cache-Control helpers for homepage APIs."""
from django.http import HttpResponse
from django.test import SimpleTestCase, override_settings
from rest_framework.response import Response
from rest_framework.test import APIRequestFactory, APITestCase

from apps.common.auth_cookies import (
    SCOPE_USER,
    clear_auth_cookie,
    set_auth_cookie,
)
from apps.common.http_cache import (
    HOME_PUBLIC_CACHE,
    PublicCacheMixin,
    apply_public_cache,
)
from rest_framework.views import APIView


class HttpCacheHelpersTests(SimpleTestCase):
    def test_apply_public_cache_sets_control_and_vary(self):
        res = apply_public_cache(HttpResponse(b'ok'))
        self.assertEqual(res['Cache-Control'], HOME_PUBLIC_CACHE)
        self.assertIn('Accept', res['Vary'])

    def test_apply_public_cache_keeps_existing_vary(self):
        res = HttpResponse(b'ok')
        res['Vary'] = 'Origin'
        apply_public_cache(res)
        self.assertIn('Origin', res['Vary'])
        self.assertIn('Accept', res['Vary'])


class _CachedView(PublicCacheMixin, APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        return Response({'ok': True})


class PublicCacheMixinTests(APITestCase):
    def test_mixin_adds_cache_on_get(self):
        factory = APIRequestFactory()
        request = factory.get('/x/')
        response = _CachedView.as_view()(request)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Cache-Control'], HOME_PUBLIC_CACHE)


class AuthCookieDomainTests(SimpleTestCase):
    @override_settings(DEBUG=False, AUTH_COOKIE_DOMAIN='.coremega.ir')
    def test_set_cookie_includes_shared_domain(self):
        res = HttpResponse()
        set_auth_cookie(res, SCOPE_USER, 'tok')
        # Django stores cookies on response.cookies
        morsel = res.cookies.get('cm_auth_user')
        self.assertIsNotNone(morsel)
        self.assertEqual(morsel['domain'], '.coremega.ir')

    @override_settings(DEBUG=False, AUTH_COOKIE_DOMAIN='.coremega.ir')
    def test_clear_cookie_targets_shared_domain(self):
        res = HttpResponse()
        clear_auth_cookie(res, SCOPE_USER)
        morsel = res.cookies.get('cm_auth_user')
        self.assertIsNotNone(morsel)
        self.assertEqual(morsel['domain'], '.coremega.ir')
