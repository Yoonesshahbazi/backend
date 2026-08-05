from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.common.models import BlogPost
from apps.common.services_blog_writer import publish_original_post
from apps.common.seo_blog_posts import ORIGINAL_SOURCE_PREFIX

User = get_user_model()


class BlogWriterPublishTests(TestCase):
    def setUp(self):
        Game.objects.create(
            id='ps-astro',
            title='Astro Bot',
            title_fa='آسترو بات',
            console='playstation',
            legal_account=True,
        )

    def test_publish_original_post_sets_indexable_and_cta(self):
        result = publish_original_post(
            title_fa='آسترو بات؛ قبل خرید چی چک کنیم؟',
            body_fa='<p>ظرفیت و قیمت را مقایسه کن.</p>',
            game_id='ps-astro',
            cover_image='/media/blog/astro.webp',
        )
        self.assertTrue(result['ok'])
        post = BlogPost.objects.get(slug=result['post']['slug'])
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertTrue(post.source_url.startswith(ORIGINAL_SOURCE_PREFIX))
        self.assertEqual(post.related_game_id, 'ps-astro')
        self.assertEqual(post.cover_image, '/media/blog/astro.webp')
        self.assertIn('/game/ps-astro', post.body_fa)

    def test_publish_api_requires_staff(self):
        client = APIClient()
        res = client.post(
            '/api/v1/manage/blog-writer/publish/',
            {'titleFa': 'x', 'bodyFa': '<p>y</p>'},
            format='json',
        )
        self.assertIn(res.status_code, (401, 403))

    def test_publish_api_staff_ok(self):
        user = User.objects.create_user(
            username='staffwriter',
            password='x',
            is_staff=True,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        res = client.post(
            '/api/v1/manage/blog-writer/publish/',
            {
                'titleFa': 'تست دستیار نویسنده',
                'bodyFa': '<p>متن تستی برای انتشار.</p>',
                'gameId': 'ps-astro',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        self.assertTrue(res.data.get('ok'))
        self.assertTrue(
            BlogPost.objects.filter(slug=res.data['post']['slug']).exists()
        )
