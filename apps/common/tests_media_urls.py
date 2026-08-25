from django.test import SimpleTestCase, override_settings

from apps.common.media_service import public_media_url
from apps.common.media_urls import _HASHED_MEDIA
from apps.marketplace.click_views import public_go_url


class HashedMediaCachePatternTests(SimpleTestCase):
    def test_matches_content_hashed_cover_filenames(self):
        self.assertTrue(_HASHED_MEDIA.search('covers/ps-immortals-of-aveum-6349d95d5f.webp'))
        self.assertTrue(
            _HASHED_MEDIA.search('covers/ps-sleeping-dogs-definitive-edition-c81fd8b24b.webp')
        )

    def test_skips_unhashed_paths(self):
        self.assertFalse(_HASHED_MEDIA.search('covers/ps-control.webp'))
        self.assertFalse(_HASHED_MEDIA.search('uploads/avatar.png'))


class PublicMediaUrlTests(SimpleTestCase):
    def test_media_stays_relative_when_cdn_is_arvan_s3(self):
        with override_settings(
            MEDIA_CDN_URL='https://coremega-media-staging.s3.ir-thr-at1.arvanstorage.ir',
            PUBLIC_API_ORIGIN='https://coremega-api-staging-4929ecf2dd-coremega-api.apps.ir-central1.arvancaas.ir',
        ):
            self.assertEqual(
                public_media_url('/media/covers/ps-foo.webp'),
                '/media/covers/ps-foo.webp',
            )

    def test_rewrites_absolute_s3_cover_to_relative_media(self):
        self.assertEqual(
            public_media_url(
                'https://coremega-media-staging.s3.ir-thr-at1.arvanstorage.ir/media/covers/ps-foo.webp'
            ),
            '/media/covers/ps-foo.webp',
        )


class PublicGoUrlTests(SimpleTestCase):
    def test_production_go_url_uses_site_not_arvan_api(self):
        with override_settings(
            DEBUG=False,
            PUBLIC_SITE_ORIGIN='https://coremega.ir',
            PUBLIC_API_ORIGIN='https://coremega-api-staging-4929ecf2dd-coremega-api.apps.ir-central1.arvancaas.ir',
        ):
            url = public_go_url('e93c1850-ef59-4cdd-919d-dbdd7ed49cae')
            self.assertEqual(
                url,
                'https://coremega.ir/go/e93c1850-ef59-4cdd-919d-dbdd7ed49cae/',
            )
            self.assertNotIn('arvancaas', url)

    def test_debug_go_url_is_relative(self):
        with override_settings(
            DEBUG=True,
            PUBLIC_API_ORIGIN='https://api.arvancaas.example',
        ):
            self.assertEqual(public_go_url('abc'), '/go/abc/')
