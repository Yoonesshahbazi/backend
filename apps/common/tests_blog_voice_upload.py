from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.common.media_service import audio_extension, save_upload
from apps.common.models import BlogPost
from apps.common.services_blog_writer import normalize_writer_body, publish_original_post

User = get_user_model()


class AudioUploadHelperTests(SimpleTestCase):
    def test_audio_extension_accepts_mp3_and_m4a(self):
        mp3 = SimpleUploadedFile('note.mp3', b'ID3fake', content_type='audio/mpeg')
        m4a = SimpleUploadedFile('clip.m4a', b'ftyp', content_type='audio/mp4')
        self.assertEqual(audio_extension(mp3), '.mp3')
        self.assertEqual(audio_extension(m4a), '.m4a')

    def test_audio_extension_rejects_image(self):
        img = SimpleUploadedFile('cover.jpg', b'\xff\xd8', content_type='image/jpeg')
        with self.assertRaises(ValueError):
            audio_extension(img)

    def test_normalize_writer_body_wraps_plain_text(self):
        html = normalize_writer_body('خط اول\n\nخط دوم')
        self.assertIn('<p>خط اول</p>', html)
        self.assertIn('<p>خط دوم</p>', html)

    def test_normalize_writer_body_keeps_html(self):
        raw = '<p>بدنه آماده</p>'
        self.assertEqual(normalize_writer_body(raw), raw)


@override_settings(MEDIA_ROOT='/tmp/coremega-test-media')
class VoiceUploadPersistTests(TestCase):
    def test_save_upload_voice_folder_stores_mp3(self):
        upload = SimpleUploadedFile(
            'hello.mp3',
            b'ID3' + b'\x00' * 64,
            content_type='audio/mpeg',
        )
        result = save_upload(upload, folder='voice')
        self.assertTrue(result['ok'])
        self.assertTrue(result['path'].startswith('/media/voice/'))
        self.assertTrue(result['path'].endswith('.mp3'))

    def test_save_upload_rejects_audio_in_image_folder(self):
        upload = SimpleUploadedFile(
            'hello.mp3',
            b'ID3' + b'\x00' * 32,
            content_type='audio/mpeg',
        )
        with self.assertRaises(ValueError):
            save_upload(upload, folder='blog')


class VoiceBlogPublishTests(TestCase):
    def setUp(self):
        Game.objects.create(
            id='ps-astro',
            title='Astro Bot',
            title_fa='آسترو بات',
            console='playstation',
            legal_account=True,
        )

    def test_publish_stores_voice_url_on_blog_post(self):
        result = publish_original_post(
            title_fa='وویس تست آسترو',
            body_fa='این متن دستی است.',
            game_id='ps-astro',
            cover_image='/media/blog/astro.webp',
            voice_url='/media/voice/note.mp3',
        )
        self.assertTrue(result['ok'])
        post = BlogPost.objects.get(slug=result['post']['slug'])
        self.assertEqual(post.voice_url, '/media/voice/note.mp3')
        self.assertIn('<p>این متن دستی است.</p>', post.body_fa)
        self.assertTrue(post.is_published)
        self.assertTrue(post.admin_edited)

    def test_publish_api_accepts_voice_url(self):
        user = User.objects.create_user(
            username='voiceadmin',
            password='x',
            is_staff=True,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        res = client.post(
            '/api/v1/manage/blog-writer/publish/',
            {
                'titleFa': 'وویس دستی',
                'bodyFa': 'توضیح کوتاه وویس',
                'coverImage': '/media/blog/cover.webp',
                'voiceUrl': '/media/voice/hello.mp3',
                'gameId': 'ps-astro',
            },
            format='json',
        )
        self.assertEqual(res.status_code, 201)
        post = BlogPost.objects.get(slug=res.data['post']['slug'])
        self.assertEqual(post.voice_url, '/media/voice/hello.mp3')
        payload = res.data['post']
        self.assertEqual(
            payload.get('voiceUrl') or payload.get('voice_url'),
            '/media/voice/hello.mp3',
        )

    def test_admin_list_can_filter_voice_posts(self):
        user = User.objects.create_user(
            username='voicelist',
            password='x',
            is_staff=True,
        )
        BlogPost.objects.create(
            slug='plain-post',
            source_url='https://coremega.ir/original/plain-post',
            title_fa='بدون صدا',
            body_fa='<p>x</p>',
            is_published=True,
        )
        BlogPost.objects.create(
            slug='voice-post',
            source_url='https://coremega.ir/original/voice-post',
            title_fa='با صدا',
            body_fa='<p>y</p>',
            voice_url='/media/voice/a.mp3',
            is_published=True,
        )
        client = APIClient()
        client.force_authenticate(user=user)
        res = client.get('/api/v1/manage/blog-posts/', {'has_voice': '1'})
        self.assertEqual(res.status_code, 200)
        slugs = [row['slug'] for row in res.data.get('results') or []]
        self.assertEqual(slugs, ['voice-post'])
