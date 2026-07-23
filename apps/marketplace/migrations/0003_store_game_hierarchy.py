# Store → StoreGame → Offer(capacity) hierarchy + store crawler enrollment

from django.db import migrations, models
import django.db.models.deletion


def backfill_store_games(apps, schema_editor):
    Store = apps.get_model('marketplace', 'Store')
    StoreGame = apps.get_model('marketplace', 'StoreGame')
    Offer = apps.get_model('marketplace', 'Offer')

    # Seed crawler_key from store id when empty
    for store in Store.objects.all():
        if not store.crawler_key:
            store.crawler_key = store.id
            store.save(update_fields=['crawler_key'])

    pairs = (
        Offer.objects.order_by('store_id', 'game_id')
        .values_list('store_id', 'game_id')
        .distinct()
    )
    cache = {}
    for store_id, game_id in pairs:
        sg, _ = StoreGame.objects.get_or_create(
            store_id=store_id,
            game_id=game_id,
            defaults={'is_active': True},
        )
        cache[(store_id, game_id)] = sg.id

    for offer in Offer.objects.all().iterator():
        sg_id = cache.get((offer.store_id, offer.game_id))
        if sg_id and offer.store_game_id != sg_id:
            offer.store_game_id = sg_id
            offer.save(update_fields=['store_game_id'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
        ('marketplace', '0002_lengthen_product_url'),
    ]

    operations = [
        migrations.CreateModel(
            name='StoreGame',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('is_active', models.BooleanField(default=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'game',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='store_games',
                        to='catalog.game',
                    ),
                ),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='store_games',
                        to='marketplace.store',
                    ),
                ),
            ],
            options={
                'verbose_name': 'store game',
                'verbose_name_plural': 'store games',
                'ordering': ['store_id', 'game_id'],
            },
        ),
        migrations.AddField(
            model_name='store',
            name='api_base_url',
            field=models.URLField(
                blank=True,
                default='',
                help_text='اختیاری: endpoint جستجوی محصول (مثلاً wp-json).',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='crawler_enabled',
            field=models.BooleanField(
                default=True,
                help_text='اگر فعال باشد، کرون این فروشگاه را برای همگام‌سازی بازی/ظرفیت می‌گیرد.',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='crawler_key',
            field=models.SlugField(
                blank=True,
                default='',
                help_text='کلید آداپتر اسکرپر (معمولاً همان id). خالی = id فروشگاه.',
                max_length=64,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='last_synced_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='store',
            name='origin_url',
            field=models.URLField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='store',
            name='store_api_url',
            field=models.URLField(blank=True, default=''),
        ),
        migrations.AddField(
            model_name='offer',
            name='store_game',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='capacities',
                to='marketplace.storegame',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='games',
            field=models.ManyToManyField(
                blank=True,
                related_name='stores',
                through='marketplace.StoreGame',
                to='catalog.game',
            ),
        ),
        migrations.AlterUniqueTogether(
            name='storegame',
            unique_together={('store', 'game')},
        ),
        migrations.AddIndex(
            model_name='storegame',
            index=models.Index(fields=['store', 'is_active'], name='marketplace_store_i_635d24_idx'),
        ),
        migrations.AddIndex(
            model_name='storegame',
            index=models.Index(fields=['game', 'is_active'], name='marketplace_game_id_4f6cd8_idx'),
        ),
        migrations.RunPython(backfill_store_games, noop_reverse),
        migrations.AlterField(
            model_name='offer',
            name='store_game',
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.CASCADE,
                related_name='capacities',
                to='marketplace.storegame',
            ),
        ),
        migrations.AlterUniqueTogether(
            name='offer',
            unique_together={('game', 'store', 'capacity'), ('store_game', 'capacity')},
        ),
        migrations.AddIndex(
            model_name='offer',
            index=models.Index(fields=['store_game', 'in_stock'], name='marketplace_store_g_51e1cc_idx'),
        ),
    ]
