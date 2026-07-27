from django.contrib import admin
from .models import (
    Store,
    Capacity,
    Offer,
    StoreGame,
    SyncMeta,
    SyncJob,
    SponsorAd,
    PartnershipRequest,
    TelegramCrawlChannel,
)


class StoreGameInline(admin.TabularInline):
    model = StoreGame
    extra = 0
    autocomplete_fields = ('game',)


class OfferInline(admin.TabularInline):
    model = Offer
    fk_name = 'store_game'
    extra = 0
    fields = ('capacity', 'price', 'in_stock', 'product_url', 'synced_at')
    readonly_fields = ('synced_at',)


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name_fa',
        'name',
        'store_kind',
        'delivery_days',
        'is_active',
        'crawler_enabled',
        'crawler_key',
        'last_synced_at',
    )
    list_filter = ('is_active', 'crawler_enabled', 'store_kind')
    search_fields = ('id', 'name', 'name_fa')
    inlines = [StoreGameInline]

    def get_readonly_fields(self, request, obj=None):
        ro = list(super().get_readonly_fields(request, obj))
        # Physical stores never crawl — keep crawler fields locked in Django admin.
        if obj and obj.store_kind == Store.KIND_PHYSICAL:
            for f in ('crawler_enabled', 'crawler_key', 'api_base_url', 'store_api_url'):
                if f not in ro:
                    ro.append(f)
        return ro

    def save_model(self, request, obj, form, change):
        if obj.store_kind == Store.KIND_PHYSICAL:
            obj.crawler_enabled = False
            obj.crawler_key = ''
        super().save_model(request, obj, form, change)


@admin.register(PartnershipRequest)
class PartnershipRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'kind',
        'store_name',
        'representative_name',
        'phone',
        'status',
        'created_at',
    )
    list_filter = ('kind', 'status')
    search_fields = (
        'store_name',
        'representative_name',
        'phone',
        'website',
        'telegram_channel',
    )
    raw_id_fields = ('created_store',)


@admin.register(StoreGame)
class StoreGameAdmin(admin.ModelAdmin):
    list_display = ('store', 'game', 'is_active', 'updated_at')
    list_filter = ('store', 'is_active')
    search_fields = ('store__id', 'game__id', 'game__title')
    autocomplete_fields = ('store', 'game')
    inlines = [OfferInline]


@admin.register(Capacity)
class CapacityAdmin(admin.ModelAdmin):
    list_display = ('id', 'label', 'short')
    search_fields = ('label', 'short')


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('store_game', 'capacity', 'price', 'in_stock', 'store', 'game')
    list_filter = ('store', 'capacity', 'in_stock')
    search_fields = ('game__title', 'product_title', 'store_game__game__title')
    autocomplete_fields = ('store_game', 'game', 'store', 'capacity')
    raw_id_fields = ()


@admin.register(SyncMeta)
class SyncMetaAdmin(admin.ModelAdmin):
    list_display = ('key', 'synced_at', 'offer_count')


@admin.register(SyncJob)
class SyncJobAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'kind',
        'status',
        'done_games',
        'total_games',
        'started_at',
        'finished_at',
    )
    list_filter = ('kind', 'status')
    readonly_fields = (
        'started_at',
        'finished_at',
        'created_at',
        'updated_at',
        'log_tail',
        'summary',
        'params',
    )


@admin.register(TelegramCrawlChannel)
class TelegramCrawlChannelAdmin(admin.ModelAdmin):
    list_display = (
        'username',
        'title',
        'enabled',
        'store',
        'last_crawled_at',
        'last_status',
        'sort_order',
    )
    list_filter = ('enabled', 'last_status')
    search_fields = ('username', 'title', 'store__id')
    list_editable = ('enabled', 'sort_order')
    autocomplete_fields = ('store',)
    readonly_fields = ('last_crawled_at', 'last_status', 'last_note', 'created_at', 'updated_at')


@admin.register(SponsorAd)
class SponsorAdAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'store',
        'contract_date',
        'duration_days',
        'is_active',
        'sort_order',
    )
    list_filter = ('is_active', 'store')
    search_fields = ('id', 'title', 'title_fa', 'store__id', 'store__name_fa')
    list_editable = ('is_active', 'sort_order', 'duration_days')
    autocomplete_fields = ('store',)
