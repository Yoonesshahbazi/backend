from django.contrib import admin
from .models import ReviewVote, StoreReview


@admin.register(StoreReview)
class StoreReviewAdmin(admin.ModelAdmin):
    list_display = (
        'author',
        'store',
        'game',
        'parent',
        'likes_count',
        'dislikes_count',
        'is_published',
        'created_at',
    )
    list_filter = ('store', 'is_published', 'game')
    search_fields = ('author', 'text', 'store__id', 'game__id')
    raw_id_fields = ('parent', 'user', 'game')


@admin.register(ReviewVote)
class ReviewVoteAdmin(admin.ModelAdmin):
    list_display = ('review', 'vote', 'visitor_key', 'user', 'created_at')
    list_filter = ('vote',)
