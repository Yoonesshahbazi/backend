from django.db import models
from apps.catalog.models import Game


class Store(models.Model):
    id = models.SlugField(primary_key=True, max_length=64)
    name = models.CharField(max_length=128)
    name_fa = models.CharField(max_length=128)
    url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name_fa or self.name


class Capacity(models.Model):
    """Account capacity tiers (1 offline / 2 hybrid / 3 online)."""

    id = models.PositiveSmallIntegerField(primary_key=True)  # 1,2,3
    label = models.CharField(max_length=64)
    short = models.CharField(max_length=64)
    description = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['-id']  # 3,2,1 like UI
        verbose_name_plural = 'capacities'

    def __str__(self):
        return self.label


class Offer(models.Model):
    """In-stock (or tracked) price for a game at a store for one capacity."""

    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='offers')
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='offers')
    capacity = models.ForeignKey(Capacity, on_delete=models.PROTECT, related_name='offers')
    price = models.PositiveIntegerField(help_text='IRR toman')
    in_stock = models.BooleanField(default=True)
    product_url = models.URLField(max_length=500, blank=True, default='')
    product_title = models.CharField(max_length=512, blank=True, default='')
    synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('game', 'store', 'capacity')
        indexes = [
            models.Index(fields=['game', 'capacity', 'in_stock']),
            models.Index(fields=['store', 'in_stock']),
        ]
        ordering = ['price']

    def __str__(self):
        return f'{self.game_id} @ {self.store_id} c{self.capacity_id}'


class SyncMeta(models.Model):
    key = models.SlugField(primary_key=True, max_length=64, default='offers')
    synced_at = models.DateTimeField(null=True, blank=True)
    offer_count = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True, default='')

    def __str__(self):
        return f'{self.key} ({self.offer_count})'
