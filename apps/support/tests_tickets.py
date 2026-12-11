"""Support tickets: auth gate, categories, replies, close, and notices."""
import tempfile

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from rest_framework.test import APITestCase

from apps.accounts.models import Profile
from apps.support.models import Ticket, TicketNotice

User = get_user_model()
PNG = (
    b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
    b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\nIDATx\x9cc\x00\x01'
    b'\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82'
)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class SupportTicketApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user('buyer', password='secret123')
        Profile.objects.create(user=self.user, phone='09121111111')
        self.other = User.objects.create_user('other', password='secret123')
        Profile.objects.create(user=self.other, phone='09122222222')
        self.staff = User.objects.create_user('agent', password='secret123', is_staff=True)

    def _png(self, name='shot.png'):
        return SimpleUploadedFile(name, PNG, content_type='image/png')

    def test_anonymous_cannot_list_tickets(self):
        response = self.client.get('/api/v1/support/tickets/')
        self.assertEqual(response.status_code, 401)

    def test_user_opens_ticket_and_other_user_cannot_read_it(self):
        self.client.force_authenticate(self.user)
        created = self.client.post(
            '/api/v1/support/tickets/',
            {
                'category': 'returns',
                'subject': 'اکانت برگشت',
                'body': 'ظرفیت اشتباه تحویل شد.',
                'files': self._png(),
            },
            format='multipart',
        )
        self.assertEqual(created.status_code, 201, created.content)
        ticket_id = created.data['id']
        self.assertEqual(created.data['status'], 'open')
        self.assertEqual(created.data['category']['title'], 'مرجوع کالا')
        self.assertEqual(len(created.data['messages'][0]['attachments']), 1)
        self.assertTrue(created.data['number_label'].startswith('CM-'))

        listing = self.client.get('/api/v1/support/tickets/')
        self.assertEqual(listing.data['count'], 1)

        self.client.force_authenticate(self.other)
        hidden = self.client.get(f'/api/v1/support/tickets/{ticket_id}/')
        self.assertEqual(hidden.status_code, 404)
        attachment_id = created.data['messages'][0]['attachments'][0]['id']
        stolen = self.client.get(f'/api/v1/support/attachments/{attachment_id}/')
        self.assertEqual(stolen.status_code, 404)

    def test_rejects_third_file_and_bad_extension(self):
        self.client.force_authenticate(self.user)
        too_many = self.client.post(
            '/api/v1/support/tickets/',
            {
                'category': 'other',
                'subject': 'سه فایل',
                'body': 'نباید قبول شود.',
                'files': [self._png('a.png'), self._png('b.png'), self._png('c.png')],
            },
            format='multipart',
        )
        self.assertEqual(too_many.status_code, 400)
        bad = self.client.post(
            '/api/v1/support/tickets/',
            {
                'category': 'other',
                'subject': 'فایل بد',
                'body': 'اسکریپت نیست.',
                'files': SimpleUploadedFile('run.exe', b'MZ', content_type='application/octet-stream'),
            },
            format='multipart',
        )
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_staff_reply_notifies_user_and_reading_clears_it(self):
        self.client.force_authenticate(self.user)
        created = self.client.post(
            '/api/v1/support/tickets/',
            {
                'category': 'capacities',
                'subject': 'ظرفیت ۲',
                'body': 'فروشگاه ظرفیت را ۳ زده.',
            },
            format='multipart',
        )
        ticket_id = created.data['id']

        self.client.force_authenticate(self.staff)
        queued = self.client.get('/api/v1/manage/support/tickets/?category=capacities&status=open')
        self.assertEqual(queued.status_code, 200)
        self.assertEqual(queued.data['count'], 1)
        self.assertTrue(queued.data['results'][0]['staff_unread'])

        reply = self.client.post(
            f'/api/v1/manage/support/tickets/{ticket_id}/reply/',
            {'body': 'با فروشگاه چک کردیم. ظرفیت اصلاح شد.', 'files': self._png()},
            format='multipart',
        )
        self.assertEqual(reply.status_code, 200, reply.content)
        self.assertEqual(reply.data['status'], 'answered')

        self.client.force_authenticate(self.user)
        unread = self.client.get('/api/v1/support/unread-count/')
        self.assertEqual(unread.data['count'], 1)
        notices = self.client.get('/api/v1/support/notices/')
        self.assertEqual(notices.data['results'][0]['kind'], TicketNotice.Kind.REPLY)

        detail = self.client.get(f'/api/v1/support/tickets/{ticket_id}/')
        self.assertFalse(detail.data['user_unread'])
        self.assertEqual(self.client.get('/api/v1/support/unread-count/').data['count'], 0)
        attachment_id = reply.data['messages'][-1]['attachments'][0]['id']
        download = self.client.get(f'/api/v1/support/attachments/{attachment_id}/')
        self.assertEqual(download.status_code, 200)
        self.assertIn('image/png', download['Content-Type'])

    def test_close_blocks_reply_and_staff_can_open_for_user(self):
        self.client.force_authenticate(self.user)
        created = self.client.post(
            '/api/v1/support/tickets/',
            {'category': 'account', 'subject': 'ورود', 'body': 'رمز قبول نمی‌شود.'},
            format='multipart',
        )
        ticket_id = created.data['id']
        self.client.force_authenticate(self.staff)
        closed = self.client.post(f'/api/v1/manage/support/tickets/{ticket_id}/close/')
        self.assertEqual(closed.status_code, 200)
        self.assertEqual(closed.data['status'], 'closed')

        self.client.force_authenticate(self.user)
        blocked = self.client.post(
            f'/api/v1/support/tickets/{ticket_id}/reply/',
            {'body': 'هنوز مشکل دارم.'},
            format='multipart',
        )
        self.assertEqual(blocked.status_code, 403)
        self.assertEqual(self.client.get('/api/v1/support/unread-count/').data['count'], 1)

        self.client.force_authenticate(self.staff)
        opened = self.client.post(
            '/api/v1/manage/support/tickets/',
            {
                'userId': self.user.id,
                'category': 'account-buy',
                'subject': 'پیگیری خرید',
                'body': 'سفارش دیروز را دوباره بررسی کردیم.',
            },
            format='multipart',
        )
        self.assertEqual(opened.status_code, 201, opened.content)
        self.assertEqual(opened.data['opened_by'], 'staff')
        self.assertEqual(opened.data['user']['phone'], '09121111111')

        self.client.force_authenticate(self.user)
        mine = self.client.get('/api/v1/support/tickets/')
        self.assertEqual(mine.data['count'], 2)
        notices = self.client.get('/api/v1/support/notices/')
        kinds = {row['kind'] for row in notices.data['results']}
        self.assertIn(TicketNotice.Kind.OPENED, kinds)
        self.assertIn(TicketNotice.Kind.CLOSED, kinds)

    def test_categories_match_the_shop_set(self):
        self.client.force_authenticate(self.user)
        response = self.client.get('/api/v1/support/categories/')
        titles = [row['title'] for row in response.data]
        self.assertEqual(
            titles,
            [
                'ظرفیت ها',
                'مرجوع کالا',
                'خرید اکانت',
                'درخواست ثبت فروشگاه',
                'ثبت نام و حساب کاربری',
                'سایر',
            ],
        )
