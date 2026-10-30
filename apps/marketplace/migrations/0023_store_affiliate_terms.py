from decimal import Decimal

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0022_partnershiprequest_telegram_channel'),
    ]

    operations = [
        migrations.AddField(
            model_name='store',
            name='affiliate_enabled',
            field=models.BooleanField(
                default=False,
                help_text='اگر روشن باشد و قرارداد active، لینک outbound کد رفرال می‌گیرد.',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='show_code_on_site',
            field=models.BooleanField(
                default=False,
                help_text='نمایش کد تخفیف/رفرال به کاربر روی سایت کورمگا.',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='user_discount_percent',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0'),
                help_text='درصد تخفیف اعلام‌شده به کاربر (۰ اگر فقط کمیسیون مخفی است).',
                max_digits=5,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='commission_percent',
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal('0'),
                help_text='درصد کمیسیون کورمگا از فروش خالص تأییدشده.',
                max_digits=5,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='hold_days',
            field=models.PositiveSmallIntegerField(
                default=14,
                help_text='روزهای انتظار تأیید قبل از صورتحساب (مرجوعی/لغو).',
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='contract_status',
            field=models.CharField(
                choices=[
                    ('draft', 'draft'),
                    ('active', 'active'),
                    ('paused', 'paused'),
                ],
                db_index=True,
                default='draft',
                help_text='وضعیت قرارداد همکار: draft / active / paused.',
                max_length=16,
            ),
        ),
        migrations.AddField(
            model_name='store',
            name='settlement_notes',
            field=models.TextField(
                blank=True,
                default='',
                help_text='یادداشت تسویه: کارت/حساب، تماس، شرایط خاص.',
            ),
        ),
    ]
