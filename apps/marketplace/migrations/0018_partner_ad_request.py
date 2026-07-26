from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('marketplace', '0017_store_address_likes'),
    ]

    operations = [
        migrations.AddField(
            model_name='sponsorad',
            name='expires_at',
            field=models.DateTimeField(
                blank=True,
                help_text='پایان اعتبار انتشار؛ خالی = بدون انقضای خودکار',
                null=True,
            ),
        ),
        migrations.CreateModel(
            name='PartnerAdRequest',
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
                ('title', models.CharField(max_length=128)),
                ('banner', models.CharField(max_length=512)),
                ('link_url', models.URLField()),
                (
                    'duration',
                    models.CharField(
                        choices=[
                            ('1d', '۱ روز'),
                            ('2d', '۲ روز'),
                            ('3d', '۳ روز'),
                            ('1w', '۱ هفته'),
                            ('2w', '۲ هفته'),
                        ],
                        default='1d',
                        max_length=8,
                    ),
                ),
                (
                    'status',
                    models.CharField(
                        choices=[
                            ('pending', 'در انتظار تایید'),
                            ('approved', 'تایید و منتشر'),
                            ('rejected', 'رد شده'),
                            ('expired', 'منقضی'),
                            ('removed', 'حذف دستی'),
                        ],
                        db_index=True,
                        default='pending',
                        max_length=16,
                    ),
                ),
                ('admin_note', models.TextField(blank=True, default='')),
                ('approved_at', models.DateTimeField(blank=True, null=True)),
                ('expires_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'created_by',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='partner_ad_requests',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    'reviewed_by',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='reviewed_partner_ad_requests',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    'sponsor_ad',
                    models.OneToOneField(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='partner_request',
                        to='marketplace.sponsorad',
                    ),
                ),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='ad_requests',
                        to='marketplace.store',
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
