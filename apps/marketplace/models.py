import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone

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
    url = models.URLField(
        blank=True,
        default='',
        help_text='لینک اصلی ورود مشتری (سایت یا شبکه اجتماعی)',
    )
    telegram_url = models.URLField(
        blank=True,
        default='',
        help_text='لینک تلگرام فروشگاه (مفید برای حضوری بدون سایت)',
    )
    instagram_url = models.URLField(
        blank=True,
        default='',
        help_text='لینک اینستاگرام فروشگاه (مفید برای حضوری بدون سایت)',
    )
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
    CONTRACT_DRAFT = 'draft'
    CONTRACT_ACTIVE = 'active'
    CONTRACT_PAUSED = 'paused'
    CONTRACT_STATUS_CHOICES = (
        (CONTRACT_DRAFT, 'draft'),
        (CONTRACT_ACTIVE, 'active'),
        (CONTRACT_PAUSED, 'paused'),
    )
    affiliate_enabled = models.BooleanField(
        default=False,
        help_text='اگر روشن باشد و قرارداد active، لینک outbound کد رفرال می‌گیرد.',
    )
    show_code_on_site = models.BooleanField(
        default=False,
        help_text='نمایش کد تخفیف/رفرال به کاربر روی سایت کورمگا.',
    )
    user_discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='درصد تخفیف اعلام‌شده به کاربر (۰ اگر فقط کمیسیون مخفی است).',
    )
    commission_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        help_text='درصد کمیسیون کورمگا از فروش خالص تأییدشده.',
    )
    hold_days = models.PositiveSmallIntegerField(
        default=14,
        help_text='روزهای انتظار تأیید قبل از صورتحساب (مرجوعی/لغو).',
    )
    contract_status = models.CharField(
        max_length=16,
        choices=CONTRACT_STATUS_CHOICES,
        default=CONTRACT_DRAFT,
        db_index=True,
        help_text='وضعیت قرارداد همکار: draft / active / paused.',
    )
    settlement_notes = models.TextField(
        blank=True,
        default='',
        help_text='یادداشت تسویه: کارت/حساب، تماس، شرایط خاص.',
    )
    postback_secret = models.CharField(
        max_length=128,
        blank=True,
        default='',
        help_text='رمز پست‌بک تبدیل شریک؛ برای پذیرش تبدیل الزامی است.',
    )
    is_active = models.BooleanField(default=True)

    def affiliate_is_live(self) -> bool:
        """True when outbound should carry referral and (optionally) UI may show code."""
        code = (self.referral_code or '').strip()
        return bool(
            self.affiliate_enabled
            and self.contract_status == self.CONTRACT_ACTIVE
            and code
        )

    KIND_ONLINE = 'online'
    KIND_PHYSICAL = 'physical'
    KIND_CHOICES = (
        (KIND_ONLINE, 'online'),
        (KIND_PHYSICAL, 'physical'),
    )
    store_kind = models.CharField(
        max_length=16,
        choices=KIND_CHOICES,
        default=KIND_ONLINE,
        db_index=True,
        help_text='online = فروشگاه اینترنتی (کراول‌پذیر)؛ physical = فروشگاه حضوری',
    )
    delivery_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text='مدت تحویل بازی بر حسب روز (مثلاً ۱، ۲، ۳). خالی = نامشخص.',
    )
    address = models.TextField(
        blank=True,
        default='',
        help_text='آدرس حضوری / پستی فروشگاه (به‌ویژه برای فروشگاه‌های حضوری).',
    )
    likes_count = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text='تعداد لایک کاربران سایت برای این فروشگاه.',
    )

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

    CRAWL_OK = 'ok'
    CRAWL_EMPTY = 'empty'
    CRAWL_ERROR = 'error'
    CRAWL_NO_ADAPTER = 'no_adapter'
    CRAWL_STATUS_CHOICES = (
        (CRAWL_OK, 'ok'),
        (CRAWL_EMPTY, 'empty'),
        (CRAWL_ERROR, 'error'),
        (CRAWL_NO_ADAPTER, 'no_adapter'),
    )
    last_crawl_status = models.CharField(
        max_length=16,
        choices=CRAWL_STATUS_CHOICES,
        blank=True,
        default='',
        db_index=True,
        help_text='نتیجهٔ آخرین همگام‌سازی این فروشگاه',
    )
    last_crawl_note = models.CharField(max_length=255, blank=True, default='')
    last_crawl_at = models.DateTimeField(null=True, blank=True)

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

    @property
    def delivery_label(self) -> str:
        """Persian short label, e.g. «تحویل ۲ روزه»."""
        days = self.delivery_days
        if not days or int(days) < 1:
            return ''
        return f'تحویل {int(days)} روزه'

    @property
    def entry_url(self) -> str:
        """Best customer destination: site url, then telegram, then instagram."""
        for candidate in (self.url, self.telegram_url, self.instagram_url):
            u = (candidate or '').strip()
            if u:
                return u
        return ''

    def clean(self):
        from django.core.exceptions import ValidationError

        # Crawl is online-only; physical inventory is partner-managed.
        if self.store_kind == self.KIND_PHYSICAL and self.crawler_enabled:
            raise ValidationError(
                {
                    'crawler_enabled': (
                        'فروشگاه حضوری وارد سیستم کراول نمی‌شود. '
                        'به‌روزرسانی قیمت و موجودی بر عهده خود فروشنده است.'
                    )
                }
            )

    def save(self, *args, **kwargs):
        # Physical stores never join the crawl queue (partner Excel / panel only).
        if self.store_kind == self.KIND_PHYSICAL:
            self.crawler_enabled = False
            self.crawler_key = ''
        super().save(*args, **kwargs)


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


class SyncJob(models.Model):
    """Durable offer-sync job with progress for admin polling."""

    STATUS_PENDING = 'pending'
    STATUS_RUNNING = 'running'
    STATUS_COMPLETED = 'completed'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'pending'),
        (STATUS_RUNNING, 'running'),
        (STATUS_COMPLETED, 'completed'),
        (STATUS_FAILED, 'failed'),
    )

    kind = models.SlugField(max_length=32, default='offers', db_index=True)
    status = models.CharField(
        max_length=16, choices=STATUS_CHOICES, default=STATUS_PENDING, db_index=True
    )
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    total_games = models.PositiveIntegerField(default=0)
    done_games = models.PositiveIntegerField(default=0)
    current_game = models.CharField(max_length=255, blank=True, default='')
    params = models.JSONField(default=dict, blank=True)
    summary = models.JSONField(default=dict, blank=True)
    log_tail = models.TextField(blank=True, default='')
    error = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.kind}#{self.pk} {self.status}'

    def append_log(self, line: str, *, max_chars: int = 12000) -> None:
        text = (self.log_tail or '') + str(line) + '\n'
        if len(text) > max_chars:
            text = text[-max_chars:]
        self.log_tail = text


class OutboundClick(models.Model):
    """Tracked click from Coremega to a store product (or store home) page.

    Counting rule: only status landed/converted counts as a real store visit.
    POST /clicks/outbound/ creates pending; GET /go/<token>/ marks landed.
    Partner postback may mark converted (purchase/download).

    MVP note: user attribution (user / username / phone) lives on this row for
    speed. Carve out later into a dedicated ClickAttribution / analytics app.
    """

    STATUS_PENDING = 'pending'
    STATUS_LANDED = 'landed'
    STATUS_CONVERTED = 'converted'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'Intent (not yet visited)'),
        (STATUS_LANDED, 'Landed on store'),
        (STATUS_CONVERTED, 'Partner conversion'),
    )

    EVENT_PURCHASE = 'purchase'
    EVENT_DOWNLOAD = 'download'
    EVENT_OTHER = 'other'
    EVENT_CHOICES = (
        ('', '—'),
        (EVENT_PURCHASE, 'Purchase'),
        (EVENT_DOWNLOAD, 'Download'),
        (EVENT_OTHER, 'Other'),
    )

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
    # MVP: attributed site user (nullable for guests). Snapshot fields keep
    # phone/username readable even if the account is later deleted.
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='outbound_clicks',
    )
    username = models.CharField(max_length=150, blank=True, default='')
    phone = models.CharField(max_length=20, blank=True, default='')
    # Where the click originated. Keep small set of slugs for MVP reporting.
    SOURCE_DIRECT = 'direct'
    SOURCE_SPONSOR_HOME = 'sponsor_home'
    SOURCE_CHOICES = (
        (SOURCE_DIRECT, 'Direct / product CTA'),
        (SOURCE_SPONSOR_HOME, 'Homepage sponsor banner'),
    )
    source = models.CharField(
        max_length=32,
        choices=SOURCE_CHOICES,
        default=SOURCE_DIRECT,
        db_index=True,
        help_text='منبع کلیک: direct یا sponsor_home (بنر اسپانسر صفحهٔ اول)',
    )
    sponsor_ad = models.ForeignKey(
        'SponsorAd',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='clicks',
        help_text='اگر از بنر اسپانسر صفحهٔ اول باشد، شناسهٔ همان تبلیغ',
    )
    token = models.UUIDField(unique=True, db_index=True, editable=False, default=uuid.uuid4)
    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    landed_at = models.DateTimeField(null=True, blank=True)
    converted_at = models.DateTimeField(null=True, blank=True)
    conversion_event = models.CharField(
        max_length=16,
        choices=EVENT_CHOICES,
        blank=True,
        default='',
    )
    external_ref = models.CharField(
        max_length=128,
        blank=True,
        default='',
        help_text='شناسه سفارش/دانلود در سیستم شریک',
    )
    conversion_amount = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text='مبلغ تبدیل (تومان) از پست‌بک شریک؛ خالی = ناشناخته',
    )
    url = models.URLField(max_length=1000)
    # Same browser id as SiteVisit (cm_vid). Empty on clicks created before this field.
    visitor_key = models.CharField(max_length=64, blank=True, default='', db_index=True)
    is_internal = models.BooleanField(default=False, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['store', 'created_at']),
            models.Index(fields=['created_at']),
            models.Index(fields=['user', 'created_at']),
            models.Index(fields=['source', 'created_at']),
            models.Index(fields=['status', 'created_at']),
        ]

    def __str__(self):
        who = self.username or self.phone or 'guest'
        return f'{self.store_id} {self.status} by {who} @ {self.created_at}'

    @classmethod
    def counted_statuses(cls):
        return (cls.STATUS_LANDED, cls.STATUS_CONVERTED)


class SponsorAd(models.Model):
    """
    بنر اسپانسر ماهانه برای کاروسل صفحهٔ اصلی.
    وضعیت فعال/غیرفعال دستی است؛ مدت و تاریخ قرارداد برای مدیریت پکیج C نگه داشته می‌شود.
    """

    id = models.SlugField(primary_key=True, max_length=64)
    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='sponsor_ads',
    )
    banner = models.CharField(
        max_length=512,
        help_text='مسیر نسبی بنر روی فرانت، مثلاً /banners/sponsor-halagame.png',
    )
    title = models.CharField(max_length=128, blank=True, default='')
    title_fa = models.CharField(max_length=128, blank=True, default='')
    link_url = models.URLField(
        blank=True,
        default='',
        help_text='خالی = آدرس فروشگاه',
    )
    label = models.CharField(max_length=64, blank=True, default='اسپانسر')
    contract_date = models.DateField(
        help_text='تاریخ عقد قرارداد (ماک / واقعی)',
    )
    duration_days = models.PositiveIntegerField(
        default=10,
        help_text='مدت نمایش بنر به روز',
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text='پایان اعتبار انتشار؛ خالی = بدون انقضای خودکار',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'id']

    def __str__(self):
        return self.title_fa or self.title or self.id

    @property
    def ends_on(self):
        if self.expires_at:
            return self.expires_at.date()
        if not self.contract_date:
            return None
        from datetime import timedelta

        return self.contract_date + timedelta(days=int(self.duration_days or 0))

    @property
    def effective_link(self) -> str:
        return (self.link_url or '').strip() or (self.store.url if self.store_id else '')

    def is_live(self) -> bool:
        if not self.is_active:
            return False
        if self.expires_at and self.expires_at <= timezone.now():
            return False
        return True


class PartnerAdRequest(models.Model):
    """Seller-submitted homepage banner request; admin approves → SponsorAd."""

    DURATION_1D = '1d'
    DURATION_2D = '2d'
    DURATION_3D = '3d'
    DURATION_1W = '1w'
    DURATION_2W = '2w'
    DURATION_CHOICES = (
        (DURATION_1D, '۱ روز'),
        (DURATION_2D, '۲ روز'),
        (DURATION_3D, '۳ روز'),
        (DURATION_1W, '۱ هفته'),
        (DURATION_2W, '۲ هفته'),
    )
    DURATION_DAYS = {
        DURATION_1D: 1,
        DURATION_2D: 2,
        DURATION_3D: 3,
        DURATION_1W: 7,
        DURATION_2W: 14,
    }

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_EXPIRED = 'expired'
    STATUS_REMOVED = 'removed'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'در انتظار تایید'),
        (STATUS_APPROVED, 'تایید و منتشر'),
        (STATUS_REJECTED, 'رد شده'),
        (STATUS_EXPIRED, 'منقضی'),
        (STATUS_REMOVED, 'حذف دستی'),
    )

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='ad_requests',
    )
    title = models.CharField(max_length=128)
    banner = models.CharField(max_length=512)
    link_url = models.URLField()
    duration = models.CharField(
        max_length=8,
        choices=DURATION_CHOICES,
        default=DURATION_1D,
    )
    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    admin_note = models.TextField(blank=True, default='')
    approved_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    sponsor_ad = models.OneToOneField(
        SponsorAd,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partner_request',
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partner_ad_requests',
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_partner_ad_requests',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} ({self.store_id})'

    @property
    def duration_days(self) -> int:
        return int(self.DURATION_DAYS.get(self.duration, 1))


class PartnershipRequest(models.Model):
    """Lead form: online / physical store partnership application."""

    KIND_ONLINE = 'online'
    KIND_PHYSICAL = 'physical'
    KIND_CHOICES = (
        (KIND_ONLINE, 'online'),
        (KIND_PHYSICAL, 'physical'),
    )

    STATUS_PENDING = 'pending'
    STATUS_CONTACTED = 'contacted'
    STATUS_ACTIVATED = 'activated'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'pending'),
        (STATUS_CONTACTED, 'contacted'),
        (STATUS_ACTIVATED, 'activated'),
        (STATUS_REJECTED, 'rejected'),
    )

    CONSOLE_CHOICES = (
        'ps4',
        'ps5',
        'xbox_series_x',
        'nintendo_switch',
    )

    kind = models.CharField(max_length=16, choices=KIND_CHOICES, db_index=True)
    representative_name = models.CharField(max_length=128)
    phone = models.CharField(max_length=32)
    store_name = models.CharField(max_length=128)
    website = models.URLField(blank=True, default='')
    telegram_channel = models.CharField(
        max_length=128,
        blank=True,
        default='',
        help_text='آیدی/یوزرنیم کانال تلگرام (مثلاً OVERLORDZONE)',
    )
    postal_address = models.TextField(blank=True, default='')
    delivery_days = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        help_text='مدت تحویل اعلام‌شده در فرم همکاری (روز).',
    )
    consoles = models.JSONField(default=list, blank=True)
    terms_accepted = models.BooleanField(default=False)
    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    notes = models.TextField(blank=True, default='')
    created_store = models.ForeignKey(
        Store,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partnership_requests',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.kind}:{self.store_name} ({self.status})'


class StorePartnerAccess(models.Model):
    """Partner login: one Django user scoped to one Store."""

    store = models.OneToOneField(
        Store,
        on_delete=models.CASCADE,
        related_name='partner_access',
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='partner_access',
    )
    invite_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_active = models.BooleanField(default=True, db_index=True)
    password_rotated_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_partner_accesses',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'store partner access'
        verbose_name_plural = 'store partner accesses'

    def __str__(self):
        return f'{self.store_id} ← {self.user_id}'


class StoreLike(models.Model):
    """One like per visitor_key per store (works without login)."""

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='likes',
    )
    visitor_key = models.CharField(max_length=64, db_index=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='store_likes',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=('store', 'visitor_key'),
                name='uniq_store_like_visitor',
            )
        ]
        indexes = [
            models.Index(fields=['store', '-created_at']),
        ]

    def __str__(self):
        return f'like {self.store_id} ← {self.visitor_key[:12]}'


class PartnerCatalogImport(models.Model):
    """Excel catalog upload from partner; goes live after staff approve."""

    STATUS_PENDING = 'pending'
    STATUS_APPROVED = 'approved'
    STATUS_REJECTED = 'rejected'
    STATUS_CHOICES = (
        (STATUS_PENDING, 'pending'),
        (STATUS_APPROVED, 'approved'),
        (STATUS_REJECTED, 'rejected'),
    )

    store = models.ForeignKey(
        Store,
        on_delete=models.CASCADE,
        related_name='catalog_imports',
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partner_catalog_uploads',
    )
    file_name = models.CharField(max_length=255, blank=True, default='')
    rows = models.JSONField(default=list, blank=True)
    status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
        db_index=True,
    )
    admin_note = models.TextField(blank=True, default='')
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_partner_imports',
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'import#{self.pk} {self.store_id} ({self.status})'


class TelegramCrawlChannel(models.Model):
    """Public Telegram channels crawled into physical-store inventory."""

    STATUS_OK = 'ok'
    STATUS_EMPTY = 'empty'
    STATUS_ERROR = 'error'
    STATUS_CHOICES = (
        (STATUS_OK, 'ok'),
        (STATUS_EMPTY, 'empty'),
        (STATUS_ERROR, 'error'),
    )

    username = models.SlugField(
        max_length=64,
        unique=True,
        help_text='یوزرنیم کانال بدون @ (مثلاً gameparadise_official)',
    )
    title = models.CharField(max_length=160, blank=True, default='')
    enabled = models.BooleanField(default=True, db_index=True)
    store = models.OneToOneField(
        Store,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='telegram_channel',
        help_text='فروشگاه حضوری متناظر با این کانال',
    )
    sort_order = models.PositiveSmallIntegerField(default=0)
    last_crawled_at = models.DateTimeField(null=True, blank=True)
    last_status = models.CharField(
        max_length=16,
        choices=STATUS_CHOICES,
        blank=True,
        default='',
    )
    last_note = models.CharField(max_length=255, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'username']

    def __str__(self):
        return f'@{self.username}'

    @property
    def telegram_url(self) -> str:
        return f'https://t.me/{self.username}'
