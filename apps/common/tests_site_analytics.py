from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.common.models import AnalyticsExcludedIp, SiteVisit
from apps.common.site_analytics import (
    classify_source,
    device_from_ua,
    is_bot,
    normalize_path,
    normalize_visitor_key,
)

User = get_user_model()


class ClassifyHelpersTests(SimpleTestCase):
    def test_google_organic_from_referrer(self):
        self.assertEqual(
            classify_source('https://www.google.com/search?q=coremega'),
            SiteVisit.SOURCE_GOOGLE_ORGANIC,
        )
        self.assertEqual(
            classify_source('https://www.google.com/search', utm_medium='cpc'),
            SiteVisit.SOURCE_GOOGLE_PAID,
        )
        self.assertEqual(classify_source(''), SiteVisit.SOURCE_DIRECT)
        self.assertEqual(
            classify_source('https://t.me/coremega_game'),
            SiteVisit.SOURCE_REFERRAL,
        )

    def test_device_and_bot(self):
        self.assertEqual(device_from_ua('Mozilla/5.0 (iPhone)'), SiteVisit.DEVICE_MOBILE)
        self.assertEqual(device_from_ua('Mozilla/5.0 (Macintosh)'), SiteVisit.DEVICE_DESKTOP)
        self.assertTrue(is_bot('Googlebot/2.1'))
        self.assertFalse(is_bot('Mozilla/5.0 Safari'))

    def test_normalize(self):
        self.assertEqual(
            normalize_path('/blog/gheymat-account-gta-6?utm_source=google&q=1'),
            '/blog/gheymat-account-gta-6?q=1',
        )
        self.assertTrue(normalize_visitor_key('vid-abc-12345'))
        self.assertFalse(normalize_visitor_key('x'))


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class SiteAnalyticsApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(
            username='analytics_staff',
            password='pass-secure-1',
            is_staff=True,
        )
        self.token = Token.objects.create(user=self.staff)

    def test_collect_google_organic_and_exclude_ip(self):
        res = self.client.post(
            '/api/v1/analytics/collect/',
            {
                'path': '/blog/gheymat-account-gta-6',
                'referrer': 'https://www.google.com/search?q=gta+6',
                'visitorKey': 'visitor-test-aaaa',
            },
            format='json',
            HTTP_USER_AGENT='Mozilla/5.0 (Macintosh)',
            HTTP_X_FORWARDED_FOR='203.0.113.10',
            HTTP_X_VERCEL_IP_CITY='Tehran',
            HTTP_X_VERCEL_IP_COUNTRY='IR',
        )
        self.assertEqual(res.status_code, 204)
        visit = SiteVisit.objects.get()
        self.assertEqual(visit.source, SiteVisit.SOURCE_GOOGLE_ORGANIC)
        self.assertEqual(visit.city, 'Tehran')
        self.assertEqual(visit.device, SiteVisit.DEVICE_DESKTOP)
        self.assertTrue(visit.is_new_visitor)
        self.assertFalse(visit.is_internal)

        self.client.credentials(HTTP_AUTHORIZATION=f'Token {self.token.key}')
        summary = self.client.get('/api/v1/manage/analytics/summary/?days=30')
        self.assertEqual(summary.status_code, 200)
        self.assertEqual(summary.json()['totals']['googleOrganic'], 1)
        self.assertEqual(summary.json()['totals']['visits'], 1)

        excluded = self.client.post(
            '/api/v1/manage/analytics/exclude-ip/',
            {},
            format='json',
            HTTP_X_FORWARDED_FOR='203.0.113.10',
        )
        self.assertEqual(excluded.status_code, 200)
        self.assertTrue(AnalyticsExcludedIp.objects.filter(ip='203.0.113.10').exists())
        visit.refresh_from_db()
        self.assertTrue(visit.is_internal)

        summary2 = self.client.get('/api/v1/manage/analytics/summary/?days=30')
        self.assertEqual(summary2.json()['totals']['visits'], 0)

    def test_collect_skips_bots(self):
        res = self.client.post(
            '/api/v1/analytics/collect/',
            {'path': '/', 'visitorKey': 'visitor-test-bbbb', 'referrer': ''},
            format='json',
            HTTP_USER_AGENT='Googlebot/2.1',
        )
        self.assertEqual(res.status_code, 204)
        self.assertEqual(SiteVisit.objects.count(), 0)

    def test_summary_requires_staff(self):
        res = self.client.get('/api/v1/manage/analytics/summary/')
        self.assertIn(res.status_code, (401, 403))
