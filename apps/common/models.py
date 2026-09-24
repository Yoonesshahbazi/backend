from django.db import models


class SitePage(models.Model):
    """Editable public content pages (e.g. about / transparency)."""

    key = models.SlugField(primary_key=True, max_length=64)
    title = models.CharField(max_length=200)
    body_html = models.TextField(
        help_text='محتوای HTML صفحه. لینک‌ها را با تگ <a> بنویسید.',
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['key']
        verbose_name = 'site page'
        verbose_name_plural = 'site pages'

    def __str__(self):
        return f'{self.key}: {self.title}'


class TrustedSite(models.Model):
    """External gaming news/blog sources crawled into Coremega blog."""

    id = models.SlugField(primary_key=True, max_length=64)
    name = models.CharField(max_length=120)
    name_fa = models.CharField(max_length=120, blank=True)
    url = models.URLField()
    feed_url = models.URLField(
        blank=True,
        help_text='RSS/Atom feed URL (preferred for crawl)',
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    last_crawled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['sort_order', 'name']
        verbose_name = 'trusted site'
        verbose_name_plural = 'trusted sites'

    def __str__(self):
        return self.name_fa or self.name


class BlogPost(models.Model):
    """Localized blog post imported from a trusted site."""

    slug = models.SlugField(unique=True, max_length=220, allow_unicode=True)
    trusted_site = models.ForeignKey(
        TrustedSite,
        on_delete=models.CASCADE,
        related_name='posts',
        null=True,
        blank=True,
    )
    source_url = models.URLField(unique=True, max_length=1000)
    title = models.CharField(max_length=400, blank=True, help_text='Original title')
    title_fa = models.CharField(max_length=400)
    excerpt = models.TextField(blank=True)
    excerpt_fa = models.TextField(blank=True)
    body = models.TextField(blank=True)
    body_fa = models.TextField(blank=True)
    cover_image = models.URLField(blank=True, max_length=1000)
    voice_url = models.CharField(
        blank=True,
        max_length=4000,
        help_text='Optional uploaded voice note(s) (/media/voice/…, newline-joined)',
    )
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    # SEO: original guides + catalog-matched crawl news. Weak off-topic news stay False.
    is_indexable = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Allow Google indexing / sitemap inclusion',
    )
    related_game_id = models.SlugField(
        max_length=64,
        blank=True,
        default='',
        help_text='Catalog game matched from title (crawl enrichment)',
    )
    admin_edited = models.BooleanField(
        default=False,
        db_index=True,
        help_text='Staff edited in Admin; SEO seed must not overwrite',
    )
    crawled_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_at', '-crawled_at']
        indexes = [
            models.Index(fields=['-published_at', 'is_published']),
        ]
        verbose_name = 'blog post'
        verbose_name_plural = 'blog posts'

    def __str__(self):
        return self.title_fa or self.title or self.slug


class AnalyticsExcludedIp(models.Model):
    """Owner/admin IPs omitted from public visit stats."""

    ip = models.GenericIPAddressField(unique=True)
    label = models.CharField(max_length=80, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'excluded analytics IP'

    def __str__(self):
        return self.ip


class SiteVisit(models.Model):
    """First-party pageview (GA4 alternative — works from Iran)."""

    SOURCE_GOOGLE_ORGANIC = 'google_organic'
    SOURCE_GOOGLE_PAID = 'google_paid'
    SOURCE_DIRECT = 'direct'
    SOURCE_REFERRAL = 'referral'
    SOURCE_CHOICES = (
        (SOURCE_GOOGLE_ORGANIC, 'Google organic'),
        (SOURCE_GOOGLE_PAID, 'Google paid'),
        (SOURCE_DIRECT, 'Direct'),
        (SOURCE_REFERRAL, 'Referral'),
    )

    DEVICE_DESKTOP = 'desktop'
    DEVICE_MOBILE = 'mobile'
    DEVICE_TABLET = 'tablet'
    DEVICE_CHOICES = (
        (DEVICE_DESKTOP, 'Desktop'),
        (DEVICE_MOBILE, 'Mobile'),
        (DEVICE_TABLET, 'Tablet'),
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    path = models.CharField(max_length=300, db_index=True)
    referrer = models.CharField(max_length=500, blank=True)
    source = models.CharField(
        max_length=24, choices=SOURCE_CHOICES, default=SOURCE_DIRECT, db_index=True
    )
    visitor_key = models.CharField(max_length=64, db_index=True)
    is_new_visitor = models.BooleanField(default=False)
    device = models.CharField(
        max_length=16, choices=DEVICE_CHOICES, default=DEVICE_DESKTOP
    )
    city = models.CharField(max_length=80, blank=True, db_index=True)
    country = models.CharField(max_length=64, blank=True)
    ip_hash = models.CharField(max_length=40, blank=True, db_index=True)
    is_internal = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(
                fields=['-created_at', 'is_internal', 'source'],
                name='common_sitevisit_stats_idx',
            ),
        ]
        verbose_name = 'site visit'

    def __str__(self):
        return f'{self.path} @ {self.created_at}'
