from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0010_outbound_landed_conversion'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='store_kind',
            field=models.CharField(
                choices=[('online', 'online'), ('physical', 'physical')],
                db_index=True,
                default='online',
                help_text='online = فروشگاه اینترنتی (کراول‌پذیر)؛ physical = فروشگاه حضوری',
                max_length=16,
            ),
        ),
        migrations.CreateModel(
            name='PartnershipRequest',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kind', models.CharField(choices=[('online', 'online'), ('physical', 'physical')], db_index=True, max_length=16)),
                ('representative_name', models.CharField(max_length=128)),
                ('phone', models.CharField(max_length=32)),
                ('store_name', models.CharField(max_length=128)),
                ('website', models.URLField(blank=True, default='')),
                ('postal_address', models.TextField(blank=True, default='')),
                ('consoles', models.JSONField(blank=True, default=list)),
                ('terms_accepted', models.BooleanField(default=False)),
                ('status', models.CharField(
                    choices=[
                        ('pending', 'pending'),
                        ('contacted', 'contacted'),
                        ('activated', 'activated'),
                        ('rejected', 'rejected'),
                    ],
                    db_index=True,
                    default='pending',
                    max_length=16,
                )),
                ('notes', models.TextField(blank=True, default='')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('created_store', models.ForeignKey(
                    blank=True,
                    null=True,
                    on_delete=django.db.models.deletion.SET_NULL,
                    related_name='partnership_requests',
                    to='marketplace.store',
                )),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
