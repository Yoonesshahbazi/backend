from django.contrib import admin
from .models import StoreReview


@admin.register(StoreReview)
class StoreReviewAdmin(admin.ModelAdmin):
    list_display = ('author', 'store', 'rating', 'is_published', 'date_label')
    list_filter = ('store', 'rating', 'is_published')
