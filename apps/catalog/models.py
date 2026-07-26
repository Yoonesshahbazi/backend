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
