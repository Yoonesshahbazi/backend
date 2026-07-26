from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='game',
            name='good_value',
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.AddField(
            model_name='game',
            name='newest',
            field=models.BooleanField(db_index=True, default=False),
        ),
        migrations.AddField(
            model_name='game',
            name='popular',
            field=models.BooleanField(db_index=True, default=False),
        ),
    ]
