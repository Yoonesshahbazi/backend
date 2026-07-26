import secrets

from django.db import migrations, models


def fill_empty_postback_secrets(apps, schema_editor):
    Store = apps.get_model('marketplace', 'Store')
    for store in Store.objects.filter(postback_secret='').iterator():
        store.postback_secret = secrets.token_urlsafe(32)
        store.save(update_fields=['postback_secret'])


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ('marketplace', '0018_partner_ad_request'),
    ]

    operations = [
        migrations.RunPython(fill_empty_postback_secrets, noop_reverse),
        migrations.AlterField(
            model_name='store',
            name='postback_secret',
            field=models.CharField(
                blank=True,
                default='',
                help_text='رمز پست‌بک تبدیل شریک؛ برای پذیرش تبدیل الزامی است.',
                max_length=128,
            ),
        ),
    ]
