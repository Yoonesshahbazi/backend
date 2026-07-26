from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion
import uuid


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('marketplace', '0013_store_crawl_health'),
    ]

    operations = [
        migrations.AddField(
            model_name='outboundclick',
            name='conversion_amount',
            field=models.PositiveIntegerField(
                blank=True,
                help_text='مبلغ تبدیل (تومان) از پست‌بک شریک؛ خالی = ناشناخته',
                null=True,
            ),
        ),
        migrations.CreateModel(
            name='StorePartnerAccess',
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
                (
                    'invite_token',
                    models.UUIDField(default=uuid.uuid4, editable=False, unique=True),
                ),
                ('is_active', models.BooleanField(db_index=True, default=True)),
                ('password_rotated_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'created_by',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='created_partner_accesses',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    'store',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='partner_access',
                        to='marketplace.store',
                    ),
                ),
                (
                    'user',
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='partner_access',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'verbose_name': 'store partner access',
                'verbose_name_plural': 'store partner accesses',
            },
        ),
        migrations.CreateModel(
            name='PartnerCatalogImport',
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
                ('file_name', models.CharField(blank=True, default='', max_length=255)),
                ('rows', models.JSONField(blank=True, default=list)),
                (
                    'status',
                    models.CharField(
                        choices=[
                            ('pending', 'pending'),
                            ('approved', 'approved'),
                            ('rejected', 'rejected'),
                        ],
                        db_index=True,
                        default='pending',
                        max_length=16,
                    ),
                ),
                ('admin_note', models.TextField(blank=True, default='')),
                ('reviewed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'reviewed_by',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='reviewed_partner_imports',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='catalog_imports',
                        to='marketplace.store',
                    ),
                ),
                (
                    'uploaded_by',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='partner_catalog_uploads',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
