from django.db import models
from apps.marketplace.models import Store


class StoreReview(models.Model):
    """نظر کاربر — فقط به فروشگاه متصل است (Store → Reviews)."""

    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='reviews')
    author = models.CharField(max_length=64)
    rating = models.PositiveSmallIntegerField()  # 1..5
    text = models.TextField()
    date_label = models.CharField(max_length=32, blank=True, default='')
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.author} → {self.store_id}'
