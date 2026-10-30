"""Staff can search and patch live blog posts from Admin."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from apps.common.models import BlogPost

User = get_user_model()


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class BlogPostAdminEditTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        staff = User.objects.create_user(
            username='blog_admin',
            password='PassSecure99!',
            is_staff=True,
        )
        token = Token.objects.create(user=staff)
        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        self.post = BlogPost.objects.create(
            slug='post-dawnwalker',
            source_url='https://www.gamespot.com/articles/dawnwalker/',
            title='Dawnwalker',
            title_fa='خون سپیده‌دم',
            excerpt_fa='خلاصه',
            body_fa='<p>بدنه قبلی</p>',
            related_game_id='ps-the-blood-of-dawnwalker',
            is_published=True,
        )

    def test_search_finds_post_by_title(self):
        res = self.client.get('/api/v1/manage/blog-posts/', {'q': 'سپیده‌دم'})
        self.assertEqual(res.status_code, 200)
        slugs = [row['slug'] for row in res.data.get('results') or []]
        self.assertIn('post-dawnwalker', slugs)

    def test_search_finds_post_by_excerpt_and_spaced_slug(self):
        BlogPost.objects.create(
            slug='gta-6-7e8a7ed8',
            source_url='https://www.ign.com/articles/gta-6',
            title='GTA 6 leak',
            title_fa='لیکت جی‌تی‌ای',
            excerpt_fa='نتفلیکس گیم‌پلی را نشان داد',
            body_fa='<p>بدنه</p>',
            related_game_id='ps-gta6',
            is_published=True,
        )
        by_excerpt = self.client.get('/api/v1/manage/blog-posts/', {'q': 'نتفلیکس'})
        self.assertEqual(by_excerpt.status_code, 200)
        excerpt_slugs = [row['slug'] for row in by_excerpt.data.get('results') or []]
        self.assertIn('gta-6-7e8a7ed8', excerpt_slugs)

        by_spaced = self.client.get('/api/v1/manage/blog-posts/', {'q': 'gta 6'})
        self.assertEqual(by_spaced.status_code, 200)
        spaced_slugs = [row['slug'] for row in by_spaced.data.get('results') or []]
        self.assertIn('gta-6-7e8a7ed8', spaced_slugs)

    def test_patch_updates_body_and_cover_and_locks_seed(self):
        res = self.client.patch(
            '/api/v1/manage/blog-posts/post-dawnwalker/',
            {
                'titleFa': 'خون سپیده‌دم ویرایش‌شده',
                'bodyFa': '<p>بدنه جدید</p>',
                'coverImage': '/media/blog/dawnwalker-cover.webp',
                'excerptFa': 'خلاصه جدید',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title_fa, 'خون سپیده‌دم ویرایش‌شده')
        self.assertEqual(self.post.body_fa, '<p>بدنه جدید</p>')
        self.assertEqual(self.post.cover_image, '/media/blog/dawnwalker-cover.webp')
        self.assertTrue(self.post.admin_edited)

    def test_patch_keeps_hashed_crawl_slug(self):
        hashed = BlogPost.objects.create(
            slug='persona-4-revival-93eeaa38',
            source_url='https://www.gamesradar.com/games/persona/marie/',
            title='Persona 4 Revival',
            title_fa='Persona 4 Revival ماری را طبیعی‌تر از آنچه',
            excerpt_fa='Persona 4 Reviva l',
            body_fa='<p>Reviva l</p>',
            related_game_id='ps-persona-4-revival',
            is_published=True,
        )
        res = self.client.patch(
            '/api/v1/manage/blog-posts/persona-4-revival-93eeaa38/',
            {
                'titleFa': 'Persona 4 Revival ماری را از اول می‌آورد',
                'excerptFa': 'گیمزرادار از حرف Kazuhisa Wada در Gamescom نوشته.',
                'bodyFa': '<p>اگه Persona 4 Golden را بازی کرده باشی.</p>',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 200)
        hashed.refresh_from_db()
        self.assertEqual(hashed.slug, 'persona-4-revival-93eeaa38')
        self.assertEqual(
            hashed.title_fa, 'Persona 4 Revival ماری را از اول می‌آورد'
        )
        self.assertTrue(hashed.admin_edited)
        self.assertFalse(
            BlogPost.objects.filter(slug='خبر-persona-4-revival-ماری').exists()
        )
