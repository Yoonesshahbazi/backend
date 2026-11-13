"""Gen Z gaming voice for blog copy."""
from __future__ import annotations

from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from apps.common.blog_voice import (
    _KIND_HINTS,
    _VOICE_SYSTEM,
    _apply_colloquial_map,
    _llm_rewrite,
    _punch_up_title,
    has_untranslated_english,
    rewrite_fa_genz_ux,
    strip_llm_artifacts,
)
from apps.common.models import BlogPost
from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX
from apps.common.services_blog import (
    _article_source_text,
    format_zoomg_article,
    localize_blog_fa,
    reformat_existing_posts,
)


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
        self.assertIn('طرفدارها', _apply_colloquial_map('علاقه‌مندان بازی'))
        self.assertNotIn('فن‌ها', _apply_colloquial_map('علاقه‌مندان بازی'))

    def test_title_drops_stiff_prefix_and_stays_short(self):
        title = _punch_up_title(
            'خبر جدید: گزارش انتشار بازی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی خیلی طولانی برای تیتر'
        )
        self.assertFalse(title.startswith('خبر جدید'))
        self.assertLessEqual(len(title), 60)

    def test_title_cuts_before_english_quote_tail(self):
        title = _punch_up_title(
            'بلیزارد گوش داد؛ Diablo 4 Mythics حالا بدون عوامل تصادفی — «The random factors are gone»'
        )
        self.assertNotIn('«The', title)
        self.assertLessEqual(len(title), 60)
        self.assertIn('Diablo', title)

    def test_title_drops_dangling_conjunction(self):
        title = _punch_up_title(
            'فروش بازی‌های PlayStation حالا ۸۲٪ دیجیتال سونی می‌گه که'
        )
        self.assertFalse(title.endswith('که'))
        self.assertLessEqual(len(title), 60)

    def test_title_drops_filler_repeat_and_first_person(self):
        t = _punch_up_title(
            'بعد از ۴۷۰ ساعت؛ بازپرداخت غیرمنتظره برای Battlefield 6 یه'
        )
        self.assertFalse(t.endswith('یه'))
        self.assertIn('Battlefield 6', t)
        self.assertLessEqual(len(t), 60)

        t2 = _punch_up_title(
            'Lies of P به‌خاطر سختی، حالا تنظیمات جدید گرفت Lies of P'
        )
        self.assertFalse(t2.rstrip().endswith('Lies of P'))
        self.assertIn('Lies of P', t2)

        t3 = _punch_up_title(
            'من RPG Larian را برای بیش از 1000 ساعت بازی کرده‌ام'
        )
        self.assertFalse(t3.startswith('من '))

        t4 = _punch_up_title(
            'سه سال بعد از Lies of P؛ تیم سازنده زیر فشار سه سال پس'
        )
        self.assertFalse(t4.endswith('پس'))
        self.assertIn('Lies of P', t4)

        t5 = _punch_up_title(
            'Alan Wake 2 بعد از شروع کند بالاخره جواب داد بعد از یک'
        )
        self.assertFalse(t5.endswith('یک'))
        self.assertIn('Alan Wake 2', t5)

        t6 = _punch_up_title(
            'سازنده‌ها مود محبوب Battlefield 6 را حذف کردند مودی'
        )
        self.assertFalse(t6.endswith('مودی'))
        self.assertIn('Battlefield 6', t6)

    def test_detects_english_quotes_and_prose(self):
        self.assertTrue(
            has_untranslated_english(
                'مایک گفت «Wow, that\'s very high» و ادامه داد.',
                kind='body',
            )
        )
        self.assertTrue(
            has_untranslated_english(
                'Sony says 82 percent of PlayStation game sales are now digital downloads.',
                kind='body',
            )
        )
        self.assertFalse(
            has_untranslated_english(
                'سونی می‌گوید ۸۲٪ فروش PlayStation دیجیتاله و GTA 6 هنوز نیومده.',
                kind='body',
            )
        )


class LlmArtifactTests(SimpleTestCase):
    def test_strips_chat_wrappers_and_fences(self):
        raw = '```\nبازنویسی:\n«گیمرها تریلر جدید رو دیدن.»\n```\nامیدوارم مفید باشه'
        out = strip_llm_artifacts(raw)
        self.assertIn('گیمرها', out)
        self.assertNotIn('بازنویسی', out)
        self.assertNotIn('```', out)
        self.assertNotIn('امیدوارم', out)
        self.assertFalse(out.startswith('«'))

    def test_strips_html_from_llm_output(self):
        out = strip_llm_artifacts('<p>خبر تازه از <b>GTA 6</b></p>')
        self.assertIn('GTA 6', out)
        self.assertNotIn('<p>', out)
        self.assertNotIn('<b>', out)

    def test_strips_title_lead_labels(self):
        out = strip_llm_artifacts(
            'عنوان: میثیک‌ها عوض شدن\nلید: بلیزارد RNG رو برداشت.\nادامه خبر.'
        )
        self.assertNotIn('عنوان:', out)
        self.assertNotIn('لید:', out)
        self.assertIn('میثیک‌ها', out)
        self.assertIn('بلیزارد', out)


class RewriteVoiceTests(SimpleTestCase):
    def setUp(self):
        from apps.common.blog_voice import reset_llm_circuit

        reset_llm_circuit()

    def tearDown(self):
        from apps.common.blog_voice import reset_llm_circuit

        reset_llm_circuit()

    def test_system_prompt_targets_article_not_brief(self):
        self.assertIn('مجلهٔ گیمینگ', _VOICE_SYSTEM)
        self.assertIn('اختراع نکن', _VOICE_SYSTEM)
        self.assertIn('چت‌بات', _VOICE_SYSTEM)
        self.assertIn('ایموجی', _VOICE_SYSTEM)
        self.assertIn('نسل‌Z', _VOICE_SYSTEM)
        self.assertIn('نقل‌قول', _VOICE_SYSTEM)
        self.assertIn('فارسی', _VOICE_SYSTEM)
        self.assertIn('چی قطعیه', _VOICE_SYSTEM)
        self.assertIn('چی شایعه است', _VOICE_SYSTEM)
        self.assertIn('وقت تهران', _VOICE_SYSTEM)
        self.assertIn('قیمت تومان نساز', _VOICE_SYSTEM)
        self.assertIn('۶۰', _KIND_HINTS['title'])
        self.assertIn('نقل‌قول', _KIND_HINTS['body'])
        self.assertIn('چی قطعیه', _KIND_HINTS['body'])
        self.assertIn('تهران', _KIND_HINTS['body'])

    def test_writer_introduces_coremega_as_a_referral_network(self):
        from apps.common.services_blog_writer import _SYSTEM

        self.assertIn('شبکه معرفی مشتری به فروشگاه‌ها و مراکز نصب بازی', _SYSTEM)
        self.assertNotIn('مقایسه‌گر قیمت', _SYSTEM)

    def test_body_rewrite_is_colloquial_without_llm(self):
        with patch('apps.common.blog_voice._llm_rewrite', return_value=None):
            out = rewrite_fa_genz_ux(
                'در این خبر کاربران می‌توانند مشاهده کنند که عنوان بازی عرضه خواهد شد.',
                kind='body',
            )
        self.assertTrue(out)
        self.assertNotIn('در این خبر', out)
        self.assertIn('گیمرها', out)

    def test_body_keeps_paragraph_breaks(self):
        src = (
            'لید کوتاه دربارهٔ تریلر جدید.\n\n'
            'در پاراگراف دوم جزئیات پلتفرم می‌آید.\n\n'
            'پاراگراف سوم جمع‌بندی است.'
        )
        with patch('apps.common.blog_voice._llm_rewrite', return_value=None):
            out = rewrite_fa_genz_ux(src, kind='body')
        self.assertGreaterEqual(out.count('\n\n'), 2)

    def test_llm_meta_response_is_cleaned(self):
        with patch(
            'apps.common.blog_voice._llm_rewrite',
            return_value='بازنویسی:\nگیمرها می‌تونن تریلر رو ببینن.',
        ):
            out = rewrite_fa_genz_ux('formal source', kind='body')
        self.assertNotIn('بازنویسی', out)
        self.assertIn('گیمرها', out)

    def test_llm_default_model_is_gemini_flash_lite(self):
        with patch('apps.common.blog_voice.requests.post') as mock_post:
            mock_post.return_value.status_code = 200
            mock_post.return_value.json.return_value = {
                'choices': [{'message': {'content': 'گیمرها تریلر رو دیدن.'}}],
            }
            with patch.dict(
                'os.environ',
                {
                    'BLOG_VOICE_API_KEY': 'test-key',
                    'BLOG_VOICE_MODEL': '',
                    'OPENAI_MODEL': '',
                },
                clear=False,
            ):
                out = _llm_rewrite('source text', kind='body')
        self.assertEqual(out, 'گیمرها تریلر رو دیدن.')
        payload = mock_post.call_args.kwargs['json']
        self.assertEqual(payload['model'], 'google/gemini-2.5-flash-lite')
        self.assertEqual(payload['max_tokens'], 1600)

    def test_liara_balance_error_trips_circuit(self):
        from apps.common.blog_voice import format_llm_user_error, llm_circuit_reason

        mock_resp = patch('apps.common.blog_voice.requests.post').start()
        self.addCleanup(patch.stopall)
        resp = mock_resp.return_value
        resp.status_code = 400
        resp.json.return_value = {
            'error': {
                'message': (
                    'Your balance must be higher than '
                    '59786.880000000005 tomans for the selected model.'
                )
            }
        }
        resp.text = 'balance must be higher'
        with patch.dict(
            'os.environ',
            {'BLOG_VOICE_API_KEY': 'test-key'},
            clear=False,
        ):
            self.assertIsNone(_llm_rewrite('first', kind='body'))
            self.assertIsNone(_llm_rewrite('second', kind='title'))
        self.assertEqual(mock_resp.call_count, 1)
        self.assertIn('balance must be higher', llm_circuit_reason().lower())
        self.assertIn('کیف پول لیارا', format_llm_user_error())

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

    def test_configured_llm_rewrites_original_without_google_translation(self):
        with patch(
            'apps.common.blog_voice.is_llm_voice_configured', return_value=True
        ):
            with patch(
                'apps.common.blog_voice._llm_rewrite',
                return_value='شروع روان فارسی.\n\n## چرا مهم است\n\nجزئیات خبر.',
            ):
                with patch('apps.common.services_blog.translate_to_fa') as tr:
                    out = localize_blog_fa(
                        'Original English article body.',
                        kind='body',
                    )
        tr.assert_not_called()
        self.assertIn('## چرا مهم است', out)

    def test_llm_failure_falls_back_to_google_then_offline_voice(self):
        with patch(
            'apps.common.blog_voice.is_llm_voice_configured', return_value=True
        ):
            with patch('apps.common.blog_voice._llm_rewrite', return_value=None):
                with patch(
                    'apps.common.services_blog.translate_to_fa',
                    return_value='کاربران می‌توانند تریلر را مشاهده کنند.',
                ) as tr:
                    out = localize_blog_fa(
                        'Players can watch the trailer.',
                        kind='body',
                    )
        tr.assert_called_once()
        self.assertIn('گیمرها', out)
        self.assertNotIn('Players', out)

    def test_llm_english_leftover_triggers_google_fallback(self):
        with patch(
            'apps.common.blog_voice.is_llm_voice_configured', return_value=True
        ):
            with patch(
                'apps.common.blog_voice._llm_rewrite',
                return_value='مایک گفت «Wow, that\'s very high» درباره فروش.',
            ):
                with patch(
                    'apps.common.services_blog.translate_to_fa',
                    return_value='مایک از فروش دیجیتال شوکه شد.',
                ) as tr:
                    out = localize_blog_fa(
                        'Mike said wow that is very high.',
                        kind='body',
                    )
        tr.assert_called_once()
        self.assertIn('مایک', out)
        self.assertNotIn('Wow', out)


class ZoomgFormatTests(SimpleTestCase):
    def test_source_html_preserves_editorial_structure_for_rewrite(self):
        text = _article_source_text(
            '<p>Lead text.</p><h2>Why it matters</h2><p>Details here.</p>'
        )
        self.assertEqual(
            text,
            'Lead text.\n\n## Why it matters\n\nDetails here.',
        )

    def test_format_keeps_short_paragraphs_and_valid_lead(self):
        title, excerpt, html = format_zoomg_article(
            'تیتر نمونه IGN',
            'لید جذاب برای گیمر.\n\nجزئیات پلتفرم و تاریخ.\n\nجمع‌بندی کوتاه.',
        )
        self.assertNotIn('IGN', title)
        self.assertTrue(excerpt.startswith('لید جذاب'))
        self.assertIn('class="blog-lead"', html)
        self.assertIn('<p>', html)
        self.assertNotIn('<script', html)
        self.assertGreaterEqual(html.count('<p'), 3)

    def test_format_trims_trailing_lead_junk(self):
        _, excerpt, html = format_zoomg_article(
            'تیتر نمونه',
            'مشکلات زیادی روی PC داشت - برخی هنوز از عدم بهینه سازی شکایت دارند -. همچنان\n\nجزئیات.',
        )
        self.assertNotIn('همچنان', excerpt)
        self.assertNotRegex(excerpt, r'-\s*$')
        self.assertIn('blog-lead', html)

    def test_format_turns_explicit_structure_marker_into_h2(self):
        _, _, html = format_zoomg_article(
            'تیتر نمونه',
            'لید مقاله.\n\n## چرا این خبر مهم است\n\nجزئیات کوتاه.',
        )
        self.assertIn(
            '<h2 class="blog-h2">چرا این خبر مهم است</h2>',
            html,
        )
        self.assertNotIn('##', html)


class ReformatSkipsSeoTests(TestCase):
    def test_reformat_skips_original_seo_posts(self):
        BlogPost.objects.create(
            slug='seo-pillar',
            source_url=f'{ORIGINAL_SOURCE_PREFIX}seo-pillar',
            title='SEO',
            title_fa='ستون سئو اصلی',
            excerpt_fa='لید سئو',
            body_fa='<p class="blog-lead">متن سئو دست‌نخورده</p>',
            body='English SEO body should not matter',
            is_published=True,
        )
        BlogPost.objects.create(
            slug='crawled-news',
            source_url='https://example.com/news/1',
            title='News Title',
            title_fa='تیتر خبری رسمی کاربران',
            excerpt_fa='خلاصه رسمی',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند.</p>',
            body='Players can see the trailer on PS5 next week.',
            is_published=True,
        )

        with patch(
            'apps.common.services_blog.localize_blog_fa',
            side_effect=lambda text, kind='body', **kw: f'بازنویسی‌شده:{text[:40]}',
        ):
            with patch('apps.common.services_blog.extract_page_cover', return_value=''):
                with patch('apps.common.services_blog.persist_remote_cover', return_value=''):
                    summary = reformat_existing_posts(
                        limit=50, persist_covers=False, log=lambda *_: None
                    )

        self.assertEqual(summary['updated'], 1)
        self.assertEqual(summary['seo_excluded'], 1)
        seo = BlogPost.objects.get(slug='seo-pillar')
        self.assertEqual(seo.body_fa, '<p class="blog-lead">متن سئو دست‌نخورده</p>')
        self.assertEqual(seo.title_fa, 'ستون سئو اصلی')
        crawled = BlogPost.objects.get(slug='crawled-news')
        self.assertNotEqual(
            crawled.body_fa, '<p>در این خبر کاربران می‌توانند مشاهده کنند.</p>'
        )
        self.assertIn('blog-lead', crawled.body_fa)

    def test_reformat_published_only_skips_unpublished(self):
        BlogPost.objects.create(
            slug='pub-news-aaaaaa1',
            source_url='https://example.com/news/pub',
            title='Published',
            title_fa='تیتر منتشرشده کاربران',
            excerpt_fa='خلاصه',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند.</p>',
            body='Players can see the trailer on PS5 next week.',
            is_published=True,
        )
        BlogPost.objects.create(
            slug='hidden-news-aaaaaa2',
            source_url='https://example.com/news/hidden',
            title='Hidden',
            title_fa='تیتر مخفی کاربران',
            excerpt_fa='خلاصه مخفی',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند.</p>',
            body='Hidden English body for unpublished post.',
            is_published=False,
        )
        with patch(
            'apps.common.services_blog.localize_blog_fa',
            side_effect=lambda text, kind='body', **kw: f'بازنویسی‌شده:{text[:40]}',
        ):
            summary = reformat_existing_posts(
                limit=50,
                persist_covers=False,
                published_only=True,
                log=lambda *_: None,
            )
        self.assertEqual(summary['updated'], 1)
        self.assertIn('blog-lead', BlogPost.objects.get(slug='pub-news-aaaaaa1').body_fa)
        self.assertEqual(
            BlogPost.objects.get(slug='hidden-news-aaaaaa2').title_fa,
            'تیتر مخفی کاربران',
        )
