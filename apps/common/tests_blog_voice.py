"""Gen Z UX-writing voice for blog copy."""
from __future__ import annotations

from django.test import SimpleTestCase
from unittest.mock import patch

from apps.common.blog_voice import (
    _apply_colloquial_map,
    _punch_up_title,
    rewrite_fa_genz_ux,
)
from apps.common.services_blog import localize_blog_fa


class ColloquialMapTests(SimpleTestCase):
    def test_formal_newsroom_becomes_spoken(self):
        src = (
            'کاربران می‌توانند عنوان بازی را مشاهده کنند. '
            'در صورتی که عرضه خواهد شد، همچنین اعلام کرد که قابل ذکر است که نسخه می‌باشد.'
        )
        out = _apply_colloquial_map(src)
        self.assertIn('گیمرها', out)
        self.assertIn('می‌تونن', out)
        self.assertIn('اگه', out)
        self.assertNotIn('می‌باشد', out)
        self.assertNotIn('کاربران', out)

    def test_title_drops_stiff_prefix_and_stays_short(self):
        title = _punch_up_title('خبر جدید: گزارش انتشار بازی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی طولانی برای تیتر')
        self.assertFalse(title.startswith('خبر جدید'))
        self.assertLessEqual(len(title), 120)


class RewriteVoiceTests(SimpleTestCase):
    def test_body_rewrite_is_colloquial_without_llm(self):
        with patch('apps.common.blog_voice._llm_rewrite', return_value=None):
            out = rewrite_fa_genz_ux(
                'در این خبر کاربران می‌توانند مشاهده کنند که عنوان بازی عرضه خواهد شد.',
                kind='body',
            )
        self.assertTrue(out)
        self.assertNotIn('در این خبر', out)
        self.assertIn('گیمرها', out)

    def test_localize_already_fa_skips_google(self):
        with patch('apps.common.services_blog.translate_to_fa') as tr:
            with patch('apps.common.blog_voice._llm_rewrite', return_value=None):
                out = localize_blog_fa(
                    'کاربران می‌توانند بازی را ببینند.',
                    kind='body',
                    already_fa=True,
                )
            tr.assert_not_called()
        self.assertIn('گیمرها', out)
        self.assertIn('می‌تونن', out)
