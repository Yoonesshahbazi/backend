from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0006_capacity_clear_labels'),
    ]

    operations = [
        migrations.CreateModel(
            name='SponsorAd',
            fields=[
                ('id', models.SlugField(max_length=64, primary_key=True, serialize=False)),
                (
                    'banner',
                    models.CharField(
                        help_text='مسیر نسبی بنر روی فرانت، مثلاً /banners/sponsor-halagame.png',
                        max_length=512,
                    ),
                ),
                ('title', models.CharField(blank=True, default='', max_length=128)),
                ('title_fa', models.CharField(blank=True, default='', max_length=128)),
                (
                    'link_url',
                    models.URLField(blank=True, default='', help_text='خالی = آدرس فروشگاه'),
                ),
                ('label', models.CharField(blank=True, default='اسپانسر', max_length=64)),
                (
                    'contract_date',
                    models.DateField(help_text='تاریخ عقد قرارداد (ماک / واقعی)'),
                ),
                (
                    'duration_days',
                    models.PositiveIntegerField(default=10, help_text='مدت نمایش بنر به روز'),
                ),
                ('is_active', models.BooleanField(default=True)),
                ('sort_order', models.PositiveIntegerField(default=0)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'store',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='sponsor_ads',
                        to='marketplace.store',
                    ),
                ),
            ],
            options={
                'ordering': ['sort_order', 'id'],
            },
        ),
    ]
