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

    slug = models.SlugField(unique=True, max_length=220)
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
