import uuid
from pathlib import Path

from django.conf import settings
from django.db import models


def support_upload_to(instance, filename):
    ext = Path(filename or '').suffix.lower()[:10]
    return f'support/{uuid.uuid4().hex}{ext}'


class TicketCategory(models.Model):
    slug = models.SlugField(max_length=40, unique=True)
    title = models.CharField(max_length=80)
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['sort_order', 'id']
        verbose_name = 'دسته تیکت'
        verbose_name_plural = 'دسته‌های تیکت'

    def __str__(self):
        return self.title


class Ticket(models.Model):
    class Status(models.TextChoices):
        OPEN = 'open', 'در انتظار پشتیبانی'
        ANSWERED = 'answered', 'پاسخ داده شده'
        CLOSED = 'closed', 'بسته شده'

    class OpenedBy(models.TextChoices):
        USER = 'user', 'کاربر'
        STAFF = 'staff', 'پشتیبانی'

    number = models.PositiveIntegerField(unique=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_tickets',
    )
    category = models.ForeignKey(
        TicketCategory,
        on_delete=models.PROTECT,
        related_name='tickets',
    )
    subject = models.CharField(max_length=160)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    opened_by = models.CharField(
        max_length=16,
        choices=OpenedBy.choices,
        default=OpenedBy.USER,
    )
    opened_by_staff = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='staff_opened_tickets',
    )
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='closed_support_tickets',
    )
    user_unread = models.BooleanField(default=False)
    staff_unread = models.BooleanField(default=False)
    last_message_at = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-last_message_at', '-id']
        indexes = [
            models.Index(fields=['user', '-last_message_at']),
            models.Index(fields=['category', 'status']),
        ]

    def __str__(self):
        return f'CM-{self.number}'


class TicketMessage(models.Model):
    class Role(models.TextChoices):
        USER = 'user', 'کاربر'
        STAFF = 'staff', 'پشتیبانی'
        SYSTEM = 'system', 'سیستم'

    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='messages',
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='support_messages',
    )
    role = models.CharField(max_length=16, choices=Role.choices)
    body = models.TextField(max_length=4000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['id']


class TicketAttachment(models.Model):
    message = models.ForeignKey(
        TicketMessage,
        on_delete=models.CASCADE,
        related_name='attachments',
    )
    file = models.FileField(upload_to=support_upload_to)
    original_name = models.CharField(max_length=180)
    size = models.PositiveIntegerField(default=0)
    content_type = models.CharField(max_length=120, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)


class TicketNotice(models.Model):
    class Kind(models.TextChoices):
        REPLY = 'reply', 'پاسخ پشتیبانی'
        CLOSED = 'closed', 'بستن تیکت'
        OPENED = 'opened', 'تیکت پشتیبانی'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='support_notices',
    )
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name='notices',
    )
    kind = models.CharField(max_length=16, choices=Kind.choices)
    summary = models.CharField(max_length=240)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-id']
        indexes = [
            models.Index(fields=['user', 'read_at']),
        ]
