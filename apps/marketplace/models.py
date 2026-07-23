from django.db import models
from apps.catalog.models import Game


class Store(models.Model):
    """
    فروشگاه.

    سلسله‌مراتب دامنه:
      Store → StoreGame (بازی‌های فروشگاه) → Offer (ظرفیت/قیمت هر بازی)
      Store → StoreReview (نظرات کاربران)

    فروشگاه‌هایی که از پنل ادمین اضافه می‌شوند با crawler_enabled
    وارد صف کرون همگام‌سازی بازی‌ها و ظرفیت‌های همان فروشگاه می‌شوند.
    """

    id = models.SlugField(primary_key=True, max_length=64)
    name = models.CharField(max_length=128)
    name_fa = models.CharField(max_length=128)
    url = models.URLField(blank=True, default='')
    logo = models.CharField(
        max_length=512,
        blank=True,
        default='',
        help_text='مسیر نسبی لوگو/فاوآیکون روی فرانت، مثلاً /stores/yungcenter.png',
    )
    referral_param = models.CharField(
        max_length=64,
        blank=True,
        default='ref',
        help_text='نام کوئری‌پارام رفرال (مثلاً ref یا utm_content).',
    )
    referral_code = models.CharField(
        max_length=128,
        blank=True,
        default='coremega',
        help_text='مقدار کد رفرال که به لینک خروجی اضافه می‌شود.',
    )
    is_active = models.BooleanField(default=True)

    # عضویت در سرویس کراولر / کرون
    crawler_enabled = models.BooleanField(
        default=True,
        help_text='اگر فعال باشد، کرون این فروشگاه را برای همگام‌سازی بازی/ظرفیت می‌گیرد.',
    )
    crawler_key = models.SlugField(
        max_length=64,
        blank=True,
        default='',
        help_text='کلید آداپتر اسکرپر (معمولاً همان id). خالی = id فروشگاه.',
    )
    api_base_url = models.URLField(
        blank=True,
        default='',
        help_text='اختیاری: endpoint جستجوی محصول (مثلاً wp-json).',
    )
    store_api_url = models.URLField(blank=True, default='')
    origin_url = models.URLField(blank=True, default='')
    last_synced_at = models.DateTimeField(null=True, blank=True)

    games = models.ManyToManyField(
        Game,
        through='StoreGame',
        related_name='stores',
        blank=True,
    )

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name_fa or self.name

    @property
    def effective_crawler_key(self) -> str:
        return (self.crawler_key or self.id or '').strip()


class Capacity(models.Model):
    """
    تعریف سراسری سطوح ظرفیت اکانت (۱ آفلاین / ۲ هیبرید / ۳ آنلاین).

    نمونه‌های قیمت‌دار هر ظرفیت روی بازیِ یک فروشگاه در مدل Offer نشسته است:
      StoreGame → Offer(capacity=…)
    """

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


class StoreGame(models.Model):
    """
    اتصال بازی به فروشگاه.

    Store → Games: وقتی فروشگاه A ساخته می‌شود، بازی‌های مختص A اینجا ثبت می‌شوند.
    """

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='store_games',
    )
    game = models.ForeignKey(
        Game,
        on_delete=models.CASCADE,
        related_name='store_games',
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('store', 'game')
        indexes = [
            models.Index(fields=['store', 'is_active']),
            models.Index(fields=['game', 'is_active']),
        ]
        ordering = ['store_id', 'game_id']
        verbose_name = 'store game'
        verbose_name_plural = 'store games'

    def __str__(self):
        return f'{self.game_id} @ {self.store_id}'


class Offer(models.Model):
    """
    ظرفیت (+ قیمت) برای یک بازی داخل یک فروشگاه.

    StoreGame → Capacities:
      فروشگاه A → بازی B → ظرفیت ۱/۲/۳ با قیمت و موجودی.
    """

    store_game = models.ForeignKey(
        StoreGame,
        on_delete=models.CASCADE,
        related_name='capacities',
    )
    capacity = models.ForeignKey(
        Capacity,
        on_delete=models.PROTECT,
        related_name='offers',
    )
    # آینه‌های denormalized برای کوئری‌های فعلی (با store_game همگام می‌مانند)
    game = models.ForeignKey(Game, on_delete=models.CASCADE, related_name='offers')
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name='offers')

    price = models.PositiveIntegerField(help_text='IRR toman')
    in_stock = models.BooleanField(default=True)
    product_url = models.URLField(max_length=500, blank=True, default='')
    product_title = models.CharField(max_length=512, blank=True, default='')
    synced_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = (
            ('store_game', 'capacity'),
            ('game', 'store', 'capacity'),
        )
        indexes = [
            models.Index(fields=['game', 'capacity', 'in_stock']),
            models.Index(fields=['store', 'in_stock']),
            models.Index(fields=['store_game', 'in_stock']),
        ]
        ordering = ['price']

    def __str__(self):
        return f'{self.game_id} @ {self.store_id} c{self.capacity_id}'

    def save(self, *args, **kwargs):
        if self.store_game_id:
            # keep denormalized FKs aligned with hierarchy
            sg = self.store_game
            self.game_id = sg.game_id
            self.store_id = sg.store_id
        super().save(*args, **kwargs)


class SyncMeta(models.Model):
    key = models.SlugField(primary_key=True, max_length=64, default='offers')
    synced_at = models.DateTimeField(null=True, blank=True)
    offer_count = models.PositiveIntegerField(default=0)
    note = models.CharField(max_length=255, blank=True, default='')

    def __str__(self):
        return f'{self.key} ({self.offer_count})'


class OutboundClick(models.Model):
    """Tracked click from Coremega to a store product (or store home) page."""

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='outbound_clicks',
    )
    game = models.ForeignKey(
        Game,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='outbound_clicks',
    )
    capacity = models.ForeignKey(
        Capacity,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='outbound_clicks',
    )
    url = models.URLField(max_length=1000)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['store', 'created_at']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f'{self.store_id} click @ {self.created_at}'
