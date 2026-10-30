from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0009_blogpost_voice_url_zip'),
    ]

    operations = [
        migrations.AlterField(
            model_name='blogpost',
            name='voice_url',
            field=models.TextField(
                blank=True,
                help_text='Optional uploaded voice note(s) (/media/voice/…, newline-joined)',
            ),
        ),
    ]
