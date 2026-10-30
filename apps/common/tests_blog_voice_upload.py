import io
import zipfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.models import Game
from apps.common.media_service import (
    AUDIO_MAX_BYTES,
    ZIP_MAX_FILES,
    audio_extension,
    is_zip_upload,
    save_upload,
)
from apps.common.models import BlogPost
from apps.common.services_blog_writer import normalize_writer_body, publish_original_post


def _zip_bytes(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return buf.getvalue()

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

    def test_save_upload_extracts_audio_from_zip(self):
        raw = _zip_bytes(
            {
                'one.mp3': b'ID3' + b'\x00' * 32,
                'nested/two.m4a': b'ftyp' + b'\x00' * 16,
                'readme.txt': b'ignore me',
            }
        )
        upload = SimpleUploadedFile('voices.zip', raw, content_type='application/zip')
        result = save_upload(upload, folder='voice')
        self.assertTrue(result['ok'])
        paths = result['paths']
        self.assertEqual(len(paths), 2)
        self.assertTrue(all(p.startswith('/media/voice/') for p in paths))
        self.assertTrue(paths[0].endswith('.mp3'))
        self.assertTrue(paths[1].endswith('.m4a'))
        self.assertEqual(result['path'], '\n'.join(paths))

    def test_save_upload_rejects_empty_zip(self):
        raw = _zip_bytes({})
        upload = SimpleUploadedFile('empty.zip', raw, content_type='application/zip')
        with self.assertRaises(ValueError) as ctx:
            save_upload(upload, folder='voice')
        self.assertIn('ZIP', str(ctx.exception))

    def test_save_upload_rejects_zip_slip(self):
        raw = _zip_bytes({'../evil.mp3': b'ID3' + b'\x00' * 16})
        upload = SimpleUploadedFile('slip.zip', raw, content_type='application/zip')
        with self.assertRaises(ValueError):
            save_upload(upload, folder='voice')

    def test_save_upload_allows_21_zip_audio_files(self):
        members = {f'track-{i:03d}.mp3': b'ID3' + bytes([i]) + b'\x00' * 8 for i in range(21)}
        upload = SimpleUploadedFile(
            'pack21.zip',
            _zip_bytes(members),
            content_type='application/zip',
        )
        result = save_upload(upload, folder='voice')
        self.assertTrue(result['ok'])
        self.assertEqual(len(result['paths']), 21)
        self.assertEqual(result['path'], '\n'.join(result['paths']))

    def test_save_upload_rejects_over_100_zip_files(self):
        members = {f'track-{i:03d}.mp3': b'ID3' + b'\x00' * 8 for i in range(ZIP_MAX_FILES + 1)}
        upload = SimpleUploadedFile(
            'too-many.zip',
            _zip_bytes(members),
            content_type='application/zip',
        )
        with self.assertRaises(ValueError) as ctx:
            save_upload(upload, folder='voice')
        self.assertIn('100', str(ctx.exception))


class VoiceSizeLimitTests(SimpleTestCase):
    def test_voice_cap_is_200mb(self):
        from django.conf import settings

        self.assertEqual(AUDIO_MAX_BYTES, 200 * 1024 * 1024)
        self.assertEqual(settings.MEDIA_VOICE_UPLOAD_MAX_BYTES, 200 * 1024 * 1024)
        self.assertGreaterEqual(
            settings.DATA_UPLOAD_MAX_MEMORY_SIZE,
            settings.MEDIA_VOICE_UPLOAD_MAX_BYTES,
        )


class ZipFileLimitTests(SimpleTestCase):
    def test_zip_allows_100_files(self):
        self.assertEqual(ZIP_MAX_FILES, 100)


@override_settings(MEDIA_ROOT='/tmp/coremega-test-media')
class VoiceSizePersistTests(TestCase):
    def test_save_upload_allows_over_old_25mb_size(self):
        upload = SimpleUploadedFile(
            'long.mp3',
            b'ID3' + b'\x00' * 32,
            content_type='audio/mpeg',
        )
        upload.size = 26 * 1024 * 1024
        result = save_upload(upload, folder='voice')
        self.assertTrue(result['ok'])

    def test_save_upload_rejects_over_200mb(self):
        upload = SimpleUploadedFile(
            'huge.mp3',
            b'ID3' + b'\x00' * 32,
            content_type='audio/mpeg',
        )
        upload.size = 201 * 1024 * 1024
        with self.assertRaises(ValueError) as ctx:
            save_upload(upload, folder='voice')
        self.assertIn('200', str(ctx.exception))


class ZipDetectTests(SimpleTestCase):
    def test_is_zip_upload_by_name_and_type(self):
        zipped = SimpleUploadedFile('pack.zip', b'PK', content_type='application/octet-stream')
        typed = SimpleUploadedFile('pack.bin', b'PK', content_type='application/zip')
        mp3 = SimpleUploadedFile('note.mp3', b'ID3', content_type='audio/mpeg')
        self.assertTrue(is_zip_upload(zipped))
        self.assertTrue(is_zip_upload(typed))
        self.assertFalse(is_zip_upload(mp3))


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

    def test_publish_keeps_100_joined_voice_paths(self):
        joined = '\n'.join(
            f'/media/voice/track-{i:03d}-abcdefghij-klmnopqrst.mp3' for i in range(100)
        )
        self.assertGreater(len(joined), 4000)
        result = publish_original_post(
            title_fa='وویس زیپ صد فایل',
            body_fa='چند قطعه صدا',
            game_id='ps-astro',
            cover_image='/media/blog/astro.webp',
            voice_url=joined,
        )
        self.assertTrue(result['ok'])
        post = BlogPost.objects.get(slug=result['post']['slug'])
        self.assertEqual(post.voice_url, joined)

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
