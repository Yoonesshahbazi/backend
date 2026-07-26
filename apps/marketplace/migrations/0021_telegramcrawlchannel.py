from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0020_sync_index_names'),
    ]

    operations = [
        migrations.CreateModel(
            name='TelegramCrawlChannel',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('username', models.SlugField(help_text='یوزرنیم کانال بدون @ (مثلاً gameparadise_official)', max_length=64, unique=True)),
                ('title', models.CharField(blank=True, default='', max_length=160)),
                ('enabled', models.BooleanField(db_index=True, default=True)),
                ('sort_order', models.PositiveSmallIntegerField(default=0)),
                ('last_crawled_at', models.DateTimeField(blank=True, null=True)),
                ('last_status', models.CharField(blank=True, choices=[('ok', 'ok'), ('empty', 'empty'), ('error', 'error')], default='', max_length=16)),
                ('last_note', models.CharField(blank=True, default='', max_length=255)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('store', models.OneToOneField(blank=True, help_text='فروشگاه حضوری متناظر با این کانال', null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='telegram_channel', to='marketplace.store')),
            ],
            options={
                'ordering': ['sort_order', 'username'],
            },
        ),
    ]
