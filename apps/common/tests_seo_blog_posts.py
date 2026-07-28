from django.test import TestCase
from django.urls import reverse

from apps.common.models import BlogPost
from apps.common.seo_blog_posts import (
    ORIGINAL_SOURCE_PREFIX,
    SEO_PILLAR_POSTS,
    ensure_seo_blog_posts,
    is_original_source_url,
)


class SeoBlogPostsTests(TestCase):
    def test_is_original_source_url(self):
        self.assertTrue(
            is_original_source_url(f'{ORIGINAL_SOURCE_PREFIX}checklist')
        )
        self.assertFalse(is_original_source_url('https://zoomg.ir/a'))

    def test_ensure_upserts_and_publishes(self):
        stats = ensure_seo_blog_posts()
        self.assertEqual(stats['created'], len(SEO_PILLAR_POSTS))
        self.assertEqual(stats['unpublished'], 0)
        self.assertEqual(
            BlogPost.objects.filter(
                source_url__startswith=ORIGINAL_SOURCE_PREFIX,
                is_published=True,
            ).count(),
            len(SEO_PILLAR_POSTS),
        )
        again = ensure_seo_blog_posts()
        self.assertEqual(again['created'], 0)
        self.assertEqual(again['updated'], len(SEO_PILLAR_POSTS))

    def test_home_teaser_excludes_original_pillars(self):
        ensure_seo_blog_posts()
        BlogPost.objects.create(
            slug='news-sample',
            source_url='https://example.com/news-1',
            title_fa='خبر نمونه',
            excerpt_fa='متن',
            body_fa='بدنه',
            is_published=True,
        )
        res = self.client.get(reverse('blog-home'))
        self.assertEqual(res.status_code, 200)
        slugs = [row['slug'] for row in res.json()]
        self.assertIn('news-sample', slugs)
        for item in SEO_PILLAR_POSTS:
            self.assertNotIn(item['slug'], slugs)
