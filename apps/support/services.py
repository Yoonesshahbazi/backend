"""Ticket lifecycle: create, reply, close, and user notices."""
from __future__ import annotations

from pathlib import Path

from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Max
from django.utils import timezone
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.support.models import (
    Ticket,
    TicketAttachment,
    TicketCategory,
    TicketMessage,
    TicketNotice,
)

User = get_user_model()

DEFAULT_CATEGORIES = (
    ('capacities', 'ظرفیت ها', 1),
    ('returns', 'مرجوع کالا', 2),
    ('account-buy', 'خرید اکانت', 3),
    ('store-request', 'درخواست ثبت فروشگاه', 4),
    ('account', 'ثبت نام و حساب کاربری', 5),
    ('other', 'سایر', 6),
)

ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.webp', '.gif', '.pdf'}
MAX_ATTACHMENTS = 2
MAX_SUBJECT = 160
MAX_BODY = 4000
FIRST_NUMBER = 1001

STATUS_LABELS = {
    Ticket.Status.OPEN: 'در انتظار پشتیبانی',
    Ticket.Status.ANSWERED: 'پاسخ داده شده',
    Ticket.Status.CLOSED: 'بسته شده',
}

NOTICE_SUMMARY = {
    TicketNotice.Kind.REPLY: 'پشتیبانی به تیکت شما پاسخ داد.',
    TicketNotice.Kind.CLOSED: 'پشتیبانی تیکت شما را بست.',
    TicketNotice.Kind.OPENED: 'پشتیبانی یک تیکت برای شما ثبت کرد.',
}


def ensure_default_categories():
    for slug, title, order in DEFAULT_CATEGORIES:
        category, created = TicketCategory.objects.get_or_create(
            slug=slug,
            defaults={'title': title, 'sort_order': order, 'is_active': True},
        )
        if not created and (category.title != title or category.sort_order != order):
            category.title = title
            category.sort_order = order
            category.is_active = True
            category.save(update_fields=['title', 'sort_order', 'is_active'])
    return TicketCategory.objects.filter(is_active=True)


def _clean_text(value, *, field, limit):
    text = str(value or '').strip()
    label = 'عنوان' if field == 'subject' else 'شرح'
    if not text:
        raise ValidationError(f'{label} را بنویس.')
    if len(text) > limit:
        raise ValidationError(f'{label} حداکثر {limit} کاراکتر است.')
    return text


def _max_bytes():
    return int(getattr(settings, 'MEDIA_UPLOAD_MAX_BYTES', 5 * 1024 * 1024))


def clean_uploads(files):
    uploads = list(files or [])
    if len(uploads) > MAX_ATTACHMENTS:
        raise ValidationError('حداکثر ۲ فایل می‌توانی پیوست کنی.')
    max_bytes = _max_bytes()
    cleaned = []
    for upload in uploads:
        name = Path(getattr(upload, 'name', '') or 'file').name
        ext = Path(name).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise ValidationError('فقط تصویر (JPG, PNG, WEBP, GIF) یا PDF مجاز است.')
        size = int(getattr(upload, 'size', 0) or 0)
        if size <= 0 or size > max_bytes:
            raise ValidationError('هر فایل باید کمتر از ۵ مگابایت باشد.')
        content_type = (getattr(upload, 'content_type', '') or '')[:120]
        cleaned.append((upload, name[:180], size, content_type))
    return cleaned


def _category_or_400(slug):
    ensure_default_categories()
    category = TicketCategory.objects.filter(slug=str(slug or '').strip(), is_active=True).first()
    if not category:
        raise ValidationError('دسته موضوع را انتخاب کن.')
    return category


def _next_number():
    current = Ticket.objects.aggregate(max_number=Max('number'))['max_number']
    return (current or (FIRST_NUMBER - 1)) + 1


def _attach(message, cleaned):
    for upload, name, size, content_type in cleaned:
        TicketAttachment.objects.create(
            message=message,
            file=upload,
            original_name=name,
            size=size,
            content_type=content_type,
        )


def _notify(ticket, kind):
    TicketNotice.objects.create(
        user=ticket.user,
        ticket=ticket,
        kind=kind,
        summary=NOTICE_SUMMARY[kind],
    )
    ticket.user_unread = True


@transaction.atomic
def open_ticket_as_user(*, user, category_slug, subject, body, files):
    category = _category_or_400(category_slug)
    subject = _clean_text(subject, field='subject', limit=MAX_SUBJECT)
    body = _clean_text(body, field='body', limit=MAX_BODY)
    cleaned = clean_uploads(files)
    now = timezone.now()
    ticket = Ticket.objects.create(
        number=_next_number(),
        user=user,
        category=category,
        subject=subject,
        status=Ticket.Status.OPEN,
        opened_by=Ticket.OpenedBy.USER,
        staff_unread=True,
        user_unread=False,
        last_message_at=now,
    )
    message = TicketMessage.objects.create(
        ticket=ticket,
        author=user,
        role=TicketMessage.Role.USER,
        body=body,
    )
    _attach(message, cleaned)
    return ticket


@transaction.atomic
def open_ticket_as_staff(*, staff, user_id, category_slug, subject, body, files):
    try:
        target_id = int(user_id)
    except (TypeError, ValueError):
        raise ValidationError('کاربر را انتخاب کن.')
    target = User.objects.filter(pk=target_id, is_active=True).first()
    if not target:
        raise ValidationError('این کاربر پیدا نشد.')
    category = _category_or_400(category_slug)
    subject = _clean_text(subject, field='subject', limit=MAX_SUBJECT)
    body = _clean_text(body, field='body', limit=MAX_BODY)
    cleaned = clean_uploads(files)
    now = timezone.now()
    ticket = Ticket.objects.create(
        number=_next_number(),
        user=target,
        category=category,
        subject=subject,
        status=Ticket.Status.ANSWERED,
        opened_by=Ticket.OpenedBy.STAFF,
        opened_by_staff=staff,
        staff_unread=False,
        user_unread=True,
        last_message_at=now,
    )
    message = TicketMessage.objects.create(
        ticket=ticket,
        author=staff,
        role=TicketMessage.Role.STAFF,
        body=body,
    )
    _attach(message, cleaned)
    _notify(ticket, TicketNotice.Kind.OPENED)
    ticket.save(update_fields=['user_unread'])
    return ticket


def _lock_ticket(ticket_id):
    ticket = (
        Ticket.objects.select_for_update()
        .select_related('category', 'user')
        .filter(pk=ticket_id)
        .first()
    )
    if not ticket:
        raise NotFound('تیکت پیدا نشد.')
    return ticket


@transaction.atomic
def reply_as_user(*, user, ticket_id, body, files):
    ticket = _lock_ticket(ticket_id)
    if ticket.user_id != user.id:
        raise NotFound('تیکت پیدا نشد.')
    if ticket.status == Ticket.Status.CLOSED:
        raise PermissionDenied('این تیکت بسته شده. برای ادامه یک تیکت تازه ثبت کن.')
    text = _clean_text(body, field='body', limit=MAX_BODY)
    cleaned = clean_uploads(files)
    message = TicketMessage.objects.create(
        ticket=ticket,
        author=user,
        role=TicketMessage.Role.USER,
        body=text,
    )
    _attach(message, cleaned)
    ticket.status = Ticket.Status.OPEN
    ticket.staff_unread = True
    ticket.user_unread = False
    ticket.last_message_at = timezone.now()
    ticket.save(
        update_fields=['status', 'staff_unread', 'user_unread', 'last_message_at', 'updated_at']
    )
    return ticket


@transaction.atomic
def reply_as_staff(*, staff, ticket_id, body, files):
    ticket = _lock_ticket(ticket_id)
    if ticket.status == Ticket.Status.CLOSED:
        raise PermissionDenied('تیکت بسته است. برای ادامه یک تیکت تازه برای کاربر ثبت کن.')
    text = _clean_text(body, field='body', limit=MAX_BODY)
    cleaned = clean_uploads(files)
    message = TicketMessage.objects.create(
        ticket=ticket,
        author=staff,
        role=TicketMessage.Role.STAFF,
        body=text,
    )
    _attach(message, cleaned)
    ticket.status = Ticket.Status.ANSWERED
    ticket.staff_unread = False
    ticket.last_message_at = timezone.now()
    _notify(ticket, TicketNotice.Kind.REPLY)
    ticket.save(
        update_fields=[
            'status',
            'staff_unread',
            'user_unread',
            'last_message_at',
            'updated_at',
        ]
    )
    return ticket


@transaction.atomic
def close_as_staff(*, staff, ticket_id):
    ticket = _lock_ticket(ticket_id)
    if ticket.status == Ticket.Status.CLOSED:
        raise ValidationError('این تیکت قبلاً بسته شده.')
    now = timezone.now()
    TicketMessage.objects.create(
        ticket=ticket,
        author=staff,
        role=TicketMessage.Role.SYSTEM,
        body='پشتیبانی این تیکت را بست.',
    )
    ticket.status = Ticket.Status.CLOSED
    ticket.closed_at = now
    ticket.closed_by = staff
    ticket.staff_unread = False
    ticket.last_message_at = now
    _notify(ticket, TicketNotice.Kind.CLOSED)
    ticket.save(
        update_fields=[
            'status',
            'closed_at',
            'closed_by',
            'staff_unread',
            'user_unread',
            'last_message_at',
            'updated_at',
        ]
    )
    return ticket


def mark_read_for_user(ticket, user):
    if ticket.user_id != user.id:
        return
    now = timezone.now()
    TicketNotice.objects.filter(ticket=ticket, user=user, read_at__isnull=True).update(read_at=now)
    if ticket.user_unread:
        ticket.user_unread = False
        ticket.save(update_fields=['user_unread'])


def mark_read_for_staff(ticket):
    if ticket.staff_unread:
        ticket.staff_unread = False
        ticket.save(update_fields=['staff_unread'])
