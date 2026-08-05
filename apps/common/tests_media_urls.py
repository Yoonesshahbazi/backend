from django.test import SimpleTestCase

from apps.common.media_urls import _HASHED_MEDIA


class HashedMediaCachePatternTests(SimpleTestCase):
    def test_matches_content_hashed_cover_filenames(self):
        self.assertTrue(_HASHED_MEDIA.search('covers/ps-immortals-of-aveum-6349d95d5f.webp'))
        self.assertTrue(
            _HASHED_MEDIA.search('covers/ps-sleeping-dogs-definitive-edition-c81fd8b24b.webp')
        )

    def test_skips_unhashed_paths(self):
        self.assertFalse(_HASHED_MEDIA.search('covers/ps-control.webp'))
        self.assertFalse(_HASHED_MEDIA.search('uploads/avatar.png'))
