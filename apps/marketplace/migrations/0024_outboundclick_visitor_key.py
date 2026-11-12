from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0023_store_affiliate_terms'),
    ]

    operations = [
        migrations.AddField(
            model_name='outboundclick',
            name='visitor_key',
            field=models.CharField(blank=True, db_index=True, default='', max_length=64),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='is_internal',
            field=models.BooleanField(db_index=True, default=False),
        ),
    ]
