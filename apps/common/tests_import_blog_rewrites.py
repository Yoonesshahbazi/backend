import json
import tempfile
from pathlib import Path

from django.core.management import CommandError, call_command
from django.test import TestCase

from apps.common.models import BlogPost


class ImportBlogRewritesTests(TestCase):
    def setUp(self):
        self.post = BlogPost.objects.create(
            slug='sample-news',
            source_url='https://example.com/sample-news',
            title_fa='تیتر قدیمی',
            excerpt_fa='خلاصه قدیمی',
            body_fa='<p>متن قدیمی</p>',
        )

    def _payload_path(self, rows):
        temp = tempfile.NamedTemporaryFile(suffix='.json', delete=False)
        temp.close()
        path = Path(temp.name)
        path.write_text(json.dumps(rows, ensure_ascii=False), encoding='utf-8')
        self.addCleanup(path.unlink, missing_ok=True)
        return str(path)

    def test_import_updates_reviewed_fields(self):
        path = self._payload_path(
            [
                {
                    'slug': self.post.slug,
                    'title_fa': 'تیتر تازه و طبیعی',
                    'excerpt_fa': 'خلاصه تازه',
                    'body_fa': '<p class="blog-lead">شروع جذاب</p><h2>اصل ماجرا</h2><p>متن</p>',
                }
            ]
        )
        call_command('import_blog_rewrites', path)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title_fa, 'تیتر تازه و طبیعی')
        self.assertIn('اصل ماجرا', self.post.body_fa)

    def test_dry_run_validates_without_updating(self):
        path = self._payload_path(
            [
                {
                    'slug': self.post.slug,
                    'title_fa': 'تیتر آزمایشی',
                    'excerpt_fa': 'خلاصه آزمایشی',
                    'body_fa': '<p>متن آزمایشی</p>',
                }
            ]
        )
        call_command('import_blog_rewrites', path, dry_run=True)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title_fa, 'تیتر قدیمی')

    def test_rejects_unsafe_html(self):
        path = self._payload_path(
            [
                {
                    'slug': self.post.slug,
                    'title_fa': 'تیتر',
                    'excerpt_fa': 'خلاصه',
                    'body_fa': '<script>alert(1)</script>',
                }
            ]
        )
        with self.assertRaises(CommandError):
            call_command('import_blog_rewrites', path)

    def test_can_unpublish_low_value_posts(self):
        low_value = BlogPost.objects.create(
            slug='title-only-news',
            source_url='https://example.com/title-only',
            title_fa='فقط تیتر',
            excerpt_fa='خلاصه',
            body_fa='<p>متن کوتاه</p>',
            is_published=True,
        )
        path = self._payload_path(
            [
                {
                    'slug': self.post.slug,
                    'title_fa': 'تیتر تازه',
                    'excerpt_fa': 'خلاصه تازه',
                    'body_fa': '<p>متن تازه</p>',
                }
            ]
        )
        call_command('import_blog_rewrites', path, unpublish=[low_value.slug])
        low_value.refresh_from_db()
        self.assertFalse(low_value.is_published)
