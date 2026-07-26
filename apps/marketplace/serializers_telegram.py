from rest_framework import serializers

from apps.marketplace.models import TelegramCrawlChannel
from apps.marketplace.telegram_crawl.sync import normalize_username


class TelegramCrawlChannelSerializer(serializers.ModelSerializer):
    telegram_url = serializers.SerializerMethodField()
    store_id = serializers.SerializerMethodField()
    store_name = serializers.SerializerMethodField()

    class Meta:
        model = TelegramCrawlChannel
        fields = (
            'id',
            'username',
            'title',
            'enabled',
            'sort_order',
            'telegram_url',
            'store_id',
            'store_name',
            'last_crawled_at',
            'last_status',
            'last_note',
            'created_at',
            'updated_at',
        )
        read_only_fields = (
            'id',
            'telegram_url',
            'store_id',
            'store_name',
            'last_crawled_at',
            'last_status',
            'last_note',
            'created_at',
            'updated_at',
        )

    def get_telegram_url(self, obj):
        return obj.telegram_url

    def get_store_id(self, obj):
        return obj.store_id or None

    def get_store_name(self, obj):
        if obj.store_id and obj.store:
            return obj.store.name_fa or obj.store.name
        return ''

    def validate_username(self, value):
        user = normalize_username(value)
        if not user or len(user) < 3:
            raise serializers.ValidationError('یوزرنیم کانال نامعتبر است.')
        if not all(c.isalnum() or c == '_' for c in user):
            raise serializers.ValidationError('یوزرنیم فقط حروف، عدد و _ مجاز است.')
        return user
