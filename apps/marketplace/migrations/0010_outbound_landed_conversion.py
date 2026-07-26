# Generated manually for store visit tracking + partner conversion

import uuid

from django.db import migrations, models


def backfill_tokens(apps, schema_editor):
    OutboundClick = apps.get_model('marketplace', 'OutboundClick')
    for click in OutboundClick.objects.filter(token__isnull=True).iterator():
        click.token = uuid.uuid4()
        click.save(update_fields=['token'])


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0009_outboundclick_sponsor_source'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='postback_secret',
            field=models.CharField(
                blank=True,
                default='',
                help_text='رمز پست‌بک تبدیل شریک؛ اگر خالی باشد فقط بدون secret پذیرفته می‌شود.',
                max_length=128,
            ),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='token',
            field=models.UUIDField(db_index=True, editable=False, null=True),
        ),
        migrations.RunPython(backfill_tokens, migrations.RunPython.noop),
        migrations.AlterField(
            model_name='outboundclick',
            name='token',
            field=models.UUIDField(
                db_index=True,
                default=uuid.uuid4,
                editable=False,
                unique=True,
            ),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='status',
            field=models.CharField(
                choices=[
                    ('pending', 'Intent (not yet visited)'),
                    ('landed', 'Landed on store'),
                    ('converted', 'Partner conversion'),
                ],
                db_index=True,
                default='pending',
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='landed_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='converted_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='conversion_event',
            field=models.CharField(
                blank=True,
                choices=[
                    ('', '—'),
                    ('purchase', 'Purchase'),
                    ('download', 'Download'),
                    ('other', 'Other'),
                ],
                default='',
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='external_ref',
            field=models.CharField(
                blank=True,
                default='',
                help_text='شناسه سفارش/دانلود در سیستم شریک',
                max_length=128,
            ),
        ),
        migrations.AddIndex(
            model_name='outboundclick',
            index=models.Index(
                fields=['status', 'created_at'],
                name='marketplace_status_c_idx',
            ),
        ),
        # Existing rows were already counted as clicks; treat them as landed
        # so historical admin totals do not drop to zero overnight.
        migrations.RunSQL(
            sql=(
                "UPDATE marketplace_outboundclick "
                "SET status = 'landed', landed_at = created_at "
                "WHERE status = 'pending' AND landed_at IS NULL"
            ),
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
