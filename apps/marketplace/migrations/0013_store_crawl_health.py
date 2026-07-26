from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0012_syncjob_crawler_waves'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='last_crawl_status',
            field=models.CharField(
                blank=True,
                choices=[
                    ('ok', 'ok'),
                    ('empty', 'empty'),
                    ('error', 'error'),
                    ('no_adapter', 'no_adapter'),
                ],
                db_index=True,
                default='',
                help_text='نتیجهٔ آخرین همگام‌سازی این فروشگاه',
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='last_crawl_note',
            field=models.CharField(blank=True, default='', max_length=255),
        ),
        migrations.AddField(
            model_name='store',
            name='last_crawl_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
    ]
