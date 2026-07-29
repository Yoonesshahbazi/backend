from django.db import models


class Console(models.TextChoices):
    PLAYSTATION = 'playstation', 'PlayStation'
    XBOX = 'xbox', 'Xbox'


class Game(models.Model):
    """Master catalog product (PlayStation / Xbox legal account game)."""

    id = models.SlugField(primary_key=True, max_length=64)
    title = models.CharField(max_length=255)
    title_fa = models.CharField(max_length=255)
    console = models.CharField(max_length=32, choices=Console.choices)
    platforms = models.JSONField(default=list)  # e.g. ["ps5"]
    release_year = models.PositiveIntegerField(null=True, blank=True)
    trending = models.BooleanField(default=False)
    featured = models.BooleanField(default=False)
    popular = models.BooleanField(default=False, db_index=True)
    good_value = models.BooleanField(default=False, db_index=True)
    newest = models.BooleanField(default=False, db_index=True)
    score = models.PositiveSmallIntegerField(null=True, blank=True)
    legal_account = models.BooleanField(default=True)
    cover = models.CharField(max_length=512, blank=True, default='')
    banner = models.CharField(max_length=512, blank=True, default='')
    description = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['title']

    def __str__(self):
        return self.title


class CoverStatus(models.TextChoices):
    VERIFIED = 'verified', 'Verified'
    UNVERIFIED = 'unverified', 'Unverified'
    REJECTED = 'rejected', 'Rejected'
    MISSING = 'missing', 'Missing'


class GameCoverAsset(models.Model):
    """Provenance + quality record for a game cover image.

    Lets the cover middleware skip art that is already correct and re-fetch
    only the wrong ones (different franchise/version/edition or low quality).
    """

    game = models.OneToOneField(
        Game,
        on_delete=models.CASCADE,
        related_name='cover_asset',
        primary_key=True,
    )
    path = models.CharField(max_length=512, blank=True, default='')
    source = models.CharField(max_length=32, blank=True, default='')
    source_title = models.CharField(max_length=255, blank=True, default='')
    source_url = models.URLField(max_length=800, blank=True, default='')
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    bytes = models.PositiveIntegerField(default=0)
    image_format = models.CharField(max_length=16, blank=True, default='')
    status = models.CharField(
        max_length=16,
        choices=CoverStatus.choices,
        default=CoverStatus.UNVERIFIED,
        db_index=True,
    )
    reason = models.CharField(max_length=255, blank=True, default='')
    checked_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Game cover asset'

    def __str__(self):
        return f'{self.game_id} · {self.status}'
