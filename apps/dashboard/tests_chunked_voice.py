from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.dashboard.chunked_upload import VOICE_CHUNK_BYTES

User = get_user_model()


@override_settings(MEDIA_ROOT='/tmp/coremega-test-chunk-media')
class ChunkedVoiceUploadApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='chunkadmin',
            password='x',
            is_staff=True,
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)

    def test_chunked_mp3_round_trip(self):
        payload = b'ID3' + b'\x00' * (VOICE_CHUNK_BYTES + 80)
        init = self.client.post(
            '/api/v1/manage/media/upload/init/',
            {
                'folder': 'voice',
                'name': 'long.mp3',
                'size': len(payload),
                'contentType': 'audio/mpeg',
            },
            format='json',
        )
        self.assertEqual(init.status_code, 201)
        upload_id = init.data.get('uploadId') or init.data.get('upload_id')
        chunk_size = init.data.get('chunkSize') or init.data.get('chunk_size')
        self.assertTrue(upload_id)
        self.assertEqual(chunk_size, VOICE_CHUNK_BYTES)
        first = payload[:VOICE_CHUNK_BYTES]
        second = payload[VOICE_CHUNK_BYTES:]
        for index, data in enumerate((first, second)):
            part = SimpleUploadedFile('long.mp3', data, content_type='audio/mpeg')
            res = self.client.post(
                '/api/v1/manage/media/upload/chunk/',
                {'uploadId': upload_id, 'index': index, 'file': part},
                format='multipart',
            )
            self.assertEqual(res.status_code, 200, res.data)
        done = self.client.post(
            '/api/v1/manage/media/upload/complete/',
            {'uploadId': upload_id},
            format='json',
        )
        self.assertEqual(done.status_code, 201, done.data)
        path = done.data.get('path') or ''
        self.assertTrue(path.startswith('/media/voice/'))
        self.assertTrue(path.endswith('.mp3'))

    def test_init_rejects_non_voice_folder(self):
        res = self.client.post(
            '/api/v1/manage/media/upload/init/',
            {'folder': 'blog', 'name': 'a.mp3', 'size': 10},
            format='json',
        )
        self.assertEqual(res.status_code, 400)
