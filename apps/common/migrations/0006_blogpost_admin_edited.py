from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0005_site_visit'),
    ]

    operations = [
        migrations.AddField(
            model_name='blogpost',
            name='admin_edited',
            field=models.BooleanField(
                db_index=True,
                default=False,
                help_text='Staff edited in Admin; SEO seed must not overwrite',
            ),
        ),
    ]
