import io
import tempfile

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.test import SimpleTestCase, override_settings
from PIL import Image

from apps.common.media_service import (
    blog_card_relative_key,
    cover_card_relative_key,
    write_blog_card_variant,
    write_cover_card_variant,
)


def _webp_bytes(w=1200, h=675, color=(30, 80, 160)):
    img = Image.new('RGB', (w, h), color)
    buf = io.BytesIO()
    img.save(buf, format='WEBP', quality=90)
    return buf.getvalue()


class BlogCardVariantTests(SimpleTestCase):
    def test_blog_card_relative_key(self):
        self.assertEqual(
            blog_card_relative_key('blog/cover-abc.webp'),
            'blog/cover-abc-800.webp',
        )
        self.assertEqual(
            blog_card_relative_key('/media/blog/cover-abc.webp'),
            'blog/cover-abc-800.webp',
        )
        self.assertEqual(
            blog_card_relative_key('blog/cover-abc-800.webp'),
            'blog/cover-abc-800.webp',
        )

    def test_write_blog_card_variant_resizes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(
                MEDIA_ROOT=tmp,
                STORAGES={
                    'default': {
                        'BACKEND': 'django.core.files.storage.FileSystemStorage',
                    },
                },
            ):
                rel = 'blog/cover-test.webp'
                raw = _webp_bytes(1080, 675)
                default_storage.save(rel, ContentFile(raw, name='cover-test.webp'))
                out = write_blog_card_variant(rel, source_bytes=raw)
                self.assertEqual(out, 'blog/cover-test-800.webp')
                self.assertTrue(default_storage.exists(out))
                with default_storage.open(out, 'rb') as fh:
                    card_bytes = fh.read()
                card = Image.open(io.BytesIO(card_bytes))
                self.assertEqual(card.size[0], 800)
                self.assertLess(len(card_bytes), len(raw))


class CoverCardVariantTests(SimpleTestCase):
    def test_cover_card_relative_key(self):
        self.assertEqual(
            cover_card_relative_key('covers/ps-warhammer-abc.webp'),
            'covers/ps-warhammer-abc-400.webp',
        )
        self.assertEqual(
            cover_card_relative_key('/media/covers/ps-warhammer-abc.webp'),
            'covers/ps-warhammer-abc-400.webp',
        )
        self.assertEqual(
            cover_card_relative_key('covers/ps-warhammer-abc-400.webp'),
            'covers/ps-warhammer-abc-400.webp',
        )

    def test_write_cover_card_variant_resizes(self):
        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(
                MEDIA_ROOT=tmp,
                STORAGES={
                    'default': {
                        'BACKEND': 'django.core.files.storage.FileSystemStorage',
                    },
                },
            ):
                rel = 'covers/ps-warhammer.webp'
                raw = _webp_bytes(600, 900)
                default_storage.save(rel, ContentFile(raw, name='ps-warhammer.webp'))
                out = write_cover_card_variant(rel, source_bytes=raw)
                self.assertEqual(out, 'covers/ps-warhammer-400.webp')
                self.assertTrue(default_storage.exists(out))
                with default_storage.open(out, 'rb') as fh:
                    card_bytes = fh.read()
                card = Image.open(io.BytesIO(card_bytes))
                self.assertEqual(card.size[0], 400)
                self.assertLess(len(card_bytes), len(raw))
