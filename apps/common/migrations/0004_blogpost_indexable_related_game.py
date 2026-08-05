from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0003_sync_index_names'),
    ]

    operations = [
        migrations.AddField(
            model_name='blogpost',
            name='is_indexable',
            field=models.BooleanField(
                db_index=True,
                default=False,
                help_text='Allow Google indexing / sitemap inclusion',
            ),
        ),
        migrations.AddField(
            model_name='blogpost',
            name='related_game_id',
            field=models.SlugField(
                blank=True,
                default='',
                help_text='Catalog game matched from title (crawl enrichment)',
                max_length=64,
            ),
        ),
    ]
