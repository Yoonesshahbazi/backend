from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
        ('marketplace', '0004_store_logo'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='referral_code',
            field=models.CharField(
                blank=True,
                default='coremega',
                help_text='مقدار کد رفرال که به لینک خروجی اضافه می‌شود.',
                max_length=128,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='referral_param',
            field=models.CharField(
                blank=True,
                default='ref',
                help_text='نام کوئری‌پارام رفرال (مثلاً ref یا utm_content).',
                max_length=64,
            ),
        ),
        migrations.CreateModel(
            name='OutboundClick',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('url', models.URLField(max_length=1000)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                (
                    'capacity',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='outbound_clicks',
                        to='marketplace.capacity',
                    ),
                ),
                (
                    'game',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='outbound_clicks',
                        to='catalog.game',
                    ),
                ),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='outbound_clicks',
                        to='marketplace.store',
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.AddIndex(
            model_name='outboundclick',
            index=models.Index(fields=['store', 'created_at'], name='marketplace_store_i_7f2c1a_idx'),
        ),
        migrations.AddIndex(
            model_name='outboundclick',
            index=models.Index(fields=['created_at'], name='marketplace_created_9c4b2e_idx'),
        ),
    ]
