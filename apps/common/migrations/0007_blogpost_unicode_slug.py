from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0006_blogpost_admin_edited'),
    ]

    operations = [
        migrations.AlterField(
            model_name='blogpost',
            name='slug',
            field=models.SlugField(allow_unicode=True, max_length=220, unique=True),
        ),
    ]
