from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0021_telegramcrawlchannel'),
    ]

    operations = [
        migrations.AddField(
            model_name='partnershiprequest',
            name='telegram_channel',
            field=models.CharField(
                blank=True,
                default='',
                help_text='آیدی/یوزرنیم کانال تلگرام (مثلاً OVERLORDZONE)',
                max_length=128,
            ),
        ),
    ]
