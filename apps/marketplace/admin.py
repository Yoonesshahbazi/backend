from django.contrib import admin
from .models import Store, Capacity, Offer, SyncMeta


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name_fa', 'name', 'is_active')


@admin.register(Capacity)
class CapacityAdmin(admin.ModelAdmin):
    list_display = ('id', 'label', 'short')


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ('game', 'store', 'capacity', 'price', 'in_stock')
    list_filter = ('store', 'capacity', 'in_stock')
    search_fields = ('game__title', 'product_title')


@admin.register(SyncMeta)
class SyncMetaAdmin(admin.ModelAdmin):
    list_display = ('key', 'synced_at', 'offer_count')
