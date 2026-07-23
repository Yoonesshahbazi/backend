from django.db import migrations


CAPACITY_COPY = {
    3: {
        'label': 'ظرفیت ۳ · فقط آنلاین',
        'short': 'فقط آنلاین',
        'description': 'بازی فقط با اتصال اینترنت اجرا می‌شود؛ معمولاً ارزان‌ترین گزینه برای تجربه آنلاین است.',
    },
    2: {
        'label': 'ظرفیت ۲ · آنلاین و آفلاین',
        'short': 'آنلاین و آفلاین',
        'description': 'پیشنهاد اصلی بیشتر گیمرها: هم آفلاین و هم آنلاین بدون قفل شدن بازی.',
    },
    1: {
        'label': 'ظرفیت ۱ · فقط آفلاین',
        'short': 'فقط آفلاین',
        'description': 'مناسب بازی کوتاه‌مدت آفلاین؛ با اتصال به اینترنت ممکن است بازی قفل شود.',
    },
}


def forwards(apps, schema_editor):
    Capacity = apps.get_model('marketplace', 'Capacity')
    for cid, data in CAPACITY_COPY.items():
        Capacity.objects.filter(id=cid).update(**data)


def backwards(apps, schema_editor):
    Capacity = apps.get_model('marketplace', 'Capacity')
    Capacity.objects.filter(id=3).update(
        label='ظرفیت ۳', short='فقط آنلاین', description='در این ظرفیت برای اجرای بازی به اینترنت نیاز است.'
    )
    Capacity.objects.filter(id=2).update(
        label='ظرفیت ۲', short='آنلاین و آفلاین', description='این ظرفیت قابلیت آفلاین و آنلاین بازی کردن را داراست.'
    )
    Capacity.objects.filter(id=1).update(
        label='ظرفیت ۱', short='فقط آفلاین', description='این ظرفیت فقط قابلیت آفلاین بازی کردن را داراست.'
    )


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0005_store_referral_outboundclick'),
    ]

    operations = [
        migrations.RunPython(forwards, backwards),
    ]
