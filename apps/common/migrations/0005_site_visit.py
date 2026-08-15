from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('common', '0004_blogpost_indexable_related_game'),
    ]

    operations = [
        migrations.CreateModel(
            name='AnalyticsExcludedIp',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('ip', models.GenericIPAddressField(unique=True)),
                ('label', models.CharField(blank=True, max_length=80)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
            ],
            options={
                'ordering': ['-created_at'],
                'verbose_name': 'excluded analytics IP',
            },
        ),
        migrations.CreateModel(
            name='SiteVisit',
            fields=[
                (
                    'id',
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name='ID',
                    ),
                ),
                ('created_at', models.DateTimeField(auto_now_add=True, db_index=True)),
                ('path', models.CharField(db_index=True, max_length=300)),
                ('referrer', models.CharField(blank=True, max_length=500)),
                (
                    'source',
                    models.CharField(
                        choices=[
                            ('google_organic', 'Google organic'),
                            ('google_paid', 'Google paid'),
                            ('direct', 'Direct'),
                            ('referral', 'Referral'),
                        ],
                        db_index=True,
                        default='direct',
                        max_length=24,
                    ),
                ),
                ('visitor_key', models.CharField(db_index=True, max_length=64)),
                ('is_new_visitor', models.BooleanField(default=False)),
                (
                    'device',
                    models.CharField(
                        choices=[
                            ('desktop', 'Desktop'),
                            ('mobile', 'Mobile'),
                            ('tablet', 'Tablet'),
                        ],
                        default='desktop',
                        max_length=16,
                    ),
                ),
                ('city', models.CharField(blank=True, db_index=True, max_length=80)),
                ('country', models.CharField(blank=True, max_length=64)),
                ('ip_hash', models.CharField(blank=True, db_index=True, max_length=40)),
                ('is_internal', models.BooleanField(db_index=True, default=False)),
            ],
            options={
                'ordering': ['-created_at'],
                'verbose_name': 'site visit',
            },
        ),
        migrations.AddIndex(
            model_name='sitevisit',
            index=models.Index(
                fields=['-created_at', 'is_internal', 'source'],
                name='common_sitevisit_stats_idx',
            ),
        ),
    ]
