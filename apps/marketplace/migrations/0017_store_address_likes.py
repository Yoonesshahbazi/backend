from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


def seed_addresses_from_partnerships(apps, schema_editor):
    PartnershipRequest = apps.get_model('marketplace', 'PartnershipRequest')
    for req in PartnershipRequest.objects.exclude(postal_address='').exclude(
        created_store_id=None
    ):
        store = req.created_store
        if store and not (store.address or '').strip():
            store.address = (req.postal_address or '')[:2000]
            store.save(update_fields=['address'])


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('marketplace', '0016_store_delivery_days'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='address',
            field=models.TextField(
                blank=True,
                default='',
                help_text='آدرس حضوری / پستی فروشگاه (به‌ویژه برای فروشگاه‌های حضوری).',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='likes_count',
            field=models.PositiveIntegerField(
                db_index=True,
                default=0,
                help_text='تعداد لایک کاربران سایت برای این فروشگاه.',
            ),
        ),
        migrations.CreateModel(
            name='StoreLike',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('visitor_key', models.CharField(db_index=True, max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='likes',
                        to='marketplace.store',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='store_likes',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
        ),
        migrations.AddConstraint(
            model_name='storelike',
            constraint=models.UniqueConstraint(
                fields=('store', 'visitor_key'),
                name='uniq_store_like_visitor',
            ),
        ),
        migrations.AddIndex(
            model_name='storelike',
            index=models.Index(
                fields=['store', '-created_at'],
                name='marketplace_storelike_store_created',
            ),
        ),
        migrations.RunPython(
            seed_addresses_from_partnerships,
            migrations.RunPython.noop,
        ),
    ]
