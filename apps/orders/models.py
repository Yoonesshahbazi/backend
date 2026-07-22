from django.db import models
from django.conf import settings
from apps.catalog.models import Game
from apps.marketplace.models import Store, Capacity


class Order(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'در انتظار'
        CONFIRMED = 'confirmed', 'تأیید شده'
        CANCELLED = 'cancelled', 'لغو شده'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
    )
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    total_price = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Order#{self.pk} by {self.user_id}'


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    game = models.ForeignKey(Game, on_delete=models.PROTECT, related_name='order_items')
    capacity = models.ForeignKey(
        Capacity, on_delete=models.PROTECT, related_name='order_items'
    )
    store = models.ForeignKey(
        Store,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='order_items',
    )
    quantity = models.PositiveSmallIntegerField(default=1)
    unit_price = models.PositiveIntegerField()
    product_title = models.CharField(max_length=512, blank=True, default='')

    def __str__(self):
        return f'{self.game_id} c{self.capacity_id} x{self.quantity}'
