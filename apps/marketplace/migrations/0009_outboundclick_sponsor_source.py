from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0008_outboundclick_user_attribution'),
    ]

    operations = [
        migrations.AddField(
            model_name='outboundclick',
            name='source',
            field=models.CharField(
                choices=[
                    ('direct', 'Direct / product CTA'),
                    ('sponsor_home', 'Homepage sponsor banner'),
                ],
                db_index=True,
                default='direct',
                help_text='منبع کلیک: direct یا sponsor_home (بنر اسپانسر صفحهٔ اول)',
                max_length=32,
            ),
        ),
        migrations.AddField(
            model_name='outboundclick',
            name='sponsor_ad',
            field=models.ForeignKey(
                blank=True,
                help_text='اگر از بنر اسپانسر صفحهٔ اول باشد، شناسهٔ همان تبلیغ',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='clicks',
                to='marketplace.sponsorad',
            ),
        ),
        migrations.AddIndex(
            model_name='outboundclick',
            index=models.Index(
                fields=['source', 'created_at'],
                name='marketplace_src_cr_outclk_idx',
            ),
        ),
    ]
