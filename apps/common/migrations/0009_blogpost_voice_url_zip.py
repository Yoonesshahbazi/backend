from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0008_blogpost_voice_url'),
    ]

    operations = [
        migrations.AlterField(
            model_name='blogpost',
            name='voice_url',
            field=models.CharField(
                blank=True,
                help_text='Optional uploaded voice note(s) (/media/voice/…, newline-joined)',
                max_length=4000,
            ),
        ),
    ]
