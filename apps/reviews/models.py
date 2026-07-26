from django.conf import settings
from django.db import models

from apps.catalog.models import Game
from apps.marketplace.models import Store


class StoreReview(models.Model):
    """User comment on a game + store (optionally a reply to another comment)."""

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='reviews')
    game = models.ForeignKey(
        Game,
        on_delete=models.CASCADE,
        related_name='reviews',
        null=True,
        blank=True,
        help_text='بازی مورد بحث؛ برای نظرات قدیمی ممکن است خالی باشد.',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviews',
    )
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='replies',
    )
    author = models.CharField(max_length=64)
    # Legacy field — no longer shown in UI; kept for old admin/seed rows.
    rating = models.PositiveSmallIntegerField(default=0, blank=True)
    text = models.TextField()
    date_label = models.CharField(max_length=32, blank=True, default='')
    likes_count = models.PositiveIntegerField(default=0)
    dislikes_count = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['game', 'is_published', '-created_at']),
            models.Index(fields=['parent', '-created_at']),
        ]

    def __str__(self):
        return f'{self.author} → {self.store_id}'


class ReviewVote(models.Model):
    """Like/dislike — one vote per visitor_key per review (works without login)."""

    VOTE_LIKE = 1
    VOTE_DISLIKE = -1
    VOTE_CHOICES = (
        (VOTE_LIKE, 'like'),
        (VOTE_DISLIKE, 'dislike'),
    )

    review = models.ForeignKey(
        StoreReview,
        on_delete=models.CASCADE,
        related_name='votes',
    )
    vote = models.SmallIntegerField(choices=VOTE_CHOICES)
    visitor_key = models.CharField(max_length=64, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='review_votes',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [('review', 'visitor_key')]
        indexes = [
            models.Index(fields=['review', 'vote']),
        ]

    def __str__(self):
        return f'vote {self.vote} on {self.review_id}'
