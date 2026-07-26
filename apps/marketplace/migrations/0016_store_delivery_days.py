from django.db import migrations, models


SEED_DELIVERY = {
    'hajigame': 2,
    'yungcenter': 1,
    'dragonshop': 3,
    'halagame': 3,
    'nakhlmarket': 1,
}


def seed_delivery_days(apps, schema_editor):
    Store = apps.get_model('marketplace', 'Store')
    for store_id, days in SEED_DELIVERY.items():
        Store.objects.filter(pk=store_id).update(delivery_days=days)


def unseed_delivery_days(apps, schema_editor):
    Store = apps.get_model('marketplace', 'Store')
    Store.objects.filter(pk__in=SEED_DELIVERY.keys()).update(delivery_days=None)


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0015_store_social_links'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='delivery_days',
            field=models.PositiveSmallIntegerField(
                blank=True,
                help_text='مدت تحویل بازی بر حسب روز (مثلاً ۱، ۲، ۳). خالی = نامشخص.',
                null=True,
            ),
        ),
        migrations.AddField(
            model_name='partnershiprequest',
            name='delivery_days',
            field=models.PositiveSmallIntegerField(
                blank=True,
                help_text='مدت تحویل اعلام‌شده در فرم همکاری (روز).',
                null=True,
            ),
        ),
        migrations.RunPython(seed_delivery_days, unseed_delivery_days),
    ]
