from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0014_partner_panel'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='instagram_url',
            field=models.URLField(
                blank=True,
                default='',
                help_text='لینک اینستاگرام فروشگاه (مفید برای حضوری بدون سایت)',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='telegram_url',
            field=models.URLField(
                blank=True,
                default='',
                help_text='لینک تلگرام فروشگاه (مفید برای حضوری بدون سایت)',
            ),
        ),
        migrations.AlterField(
            model_name='store',
            name='url',
            field=models.URLField(
                blank=True,
                default='',
                help_text='لینک اصلی ورود مشتری (سایت یا شبکه اجتماعی)',
            ),
        ),
    ]
