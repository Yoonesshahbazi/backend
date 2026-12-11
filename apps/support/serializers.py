from django.contrib.auth import get_user_model
from rest_framework import serializers

from apps.support.models import Ticket, TicketAttachment, TicketCategory, TicketMessage
from apps.support.services import STATUS_LABELS

User = get_user_model()


def _phone(user):
    profile = getattr(user, 'profile', None)
    if profile is None:
        return ''
    return profile.phone or ''


def _display_name(user):
    if not user:
        return ''
    full = f'{user.first_name or ""} {user.last_name or ""}'.strip()
    return full or user.username


class TicketCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = TicketCategory
        fields = ('slug', 'title')


class TicketAttachmentSerializer(serializers.ModelSerializer):
    url = serializers.SerializerMethodField()
    is_image = serializers.SerializerMethodField()

    class Meta:
        model = TicketAttachment
        fields = ('id', 'original_name', 'size', 'content_type', 'url', 'is_image')

    def get_url(self, obj):
        scope = self.context.get('attachment_scope') or 'user'
        if scope == 'staff':
            return f'/api/v1/manage/support/attachments/{obj.id}/'
        return f'/api/v1/support/attachments/{obj.id}/'

    def get_is_image(self, obj):
        return (obj.content_type or '').startswith('image/') or obj.original_name.lower().endswith(
            ('.jpg', '.jpeg', '.png', '.webp', '.gif')
        )


class TicketMessageSerializer(serializers.ModelSerializer):
    author_name = serializers.SerializerMethodField()
    attachments = TicketAttachmentSerializer(many=True, read_only=True)

    class Meta:
        model = TicketMessage
        fields = ('id', 'role', 'body', 'created_at', 'author_name', 'attachments')

    def get_author_name(self, obj):
        if obj.role == TicketMessage.Role.STAFF:
            return 'پشتیبانی کورمگا'
        if obj.role == TicketMessage.Role.SYSTEM:
            return 'پشتیبانی'
        return _display_name(obj.author) or 'کاربر'


class TicketUserSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    username = serializers.CharField()
    name = serializers.CharField()
    phone = serializers.CharField()


class TicketListSerializer(serializers.ModelSerializer):
    number_label = serializers.SerializerMethodField()
    status_label = serializers.SerializerMethodField()
    category = TicketCategorySerializer(read_only=True)
    preview = serializers.SerializerMethodField()
    user = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = (
            'id',
            'number',
            'number_label',
            'subject',
            'status',
            'status_label',
            'category',
            'opened_by',
            'user_unread',
            'staff_unread',
            'preview',
            'last_message_at',
            'created_at',
            'user',
        )

    def get_number_label(self, obj):
        return f'CM-{obj.number}'

    def get_status_label(self, obj):
        return STATUS_LABELS.get(obj.status, obj.status)

    def get_preview(self, obj):
        text = getattr(obj, 'preview_body', None)
        if text is None:
            last = obj.messages.order_by('-id').values_list('body', flat=True).first()
            text = last or ''
        text = ' '.join(str(text).split())
        if len(text) > 140:
            return text[:137] + '…'
        return text

    def get_user(self, obj):
        if not self.context.get('include_user'):
            return None
        user = obj.user
        return {
            'id': user.id,
            'username': user.username,
            'name': _display_name(user),
            'phone': _phone(user),
        }


class TicketDetailSerializer(TicketListSerializer):
    messages = TicketMessageSerializer(many=True, read_only=True)

    class Meta(TicketListSerializer.Meta):
        fields = TicketListSerializer.Meta.fields + ('messages', 'closed_at')
