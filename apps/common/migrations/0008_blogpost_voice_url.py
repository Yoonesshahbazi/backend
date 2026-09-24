from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0007_blogpost_unicode_slug'),
    ]

    operations = [
        migrations.AddField(
            model_name='blogpost',
            name='voice_url',
            field=models.CharField(
                blank=True,
                help_text='Optional uploaded voice note (/media/voice/…)',
                max_length=1000,
            ),
        ),
    ]
