from django.contrib import admin
from .models import Store, Capacity, Offer, StoreGame, SyncMeta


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
        'is_active',
        'crawler_enabled',
        'crawler_key',
        'last_synced_at',
    )
    list_filter = ('is_active', 'crawler_enabled')
    search_fields = ('id', 'name', 'name_fa')
    inlines = [StoreGameInline]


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
