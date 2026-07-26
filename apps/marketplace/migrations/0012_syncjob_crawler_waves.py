from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('marketplace', '0011_store_kind_partnership_request'),
    ]

    operations = [
        migrations.CreateModel(
            name='SyncJob',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('kind', models.SlugField(db_index=True, default='offers', max_length=32)),
                ('status', models.CharField(
                    choices=[
                        ('pending', 'pending'),
                        ('running', 'running'),
                        ('completed', 'completed'),
                        ('failed', 'failed'),
                    ],
                    db_index=True,
                    default='pending',
                    max_length=16,
                )),
                ('started_at', models.DateTimeField(blank=True, null=True)),
                ('finished_at', models.DateTimeField(blank=True, null=True)),
                ('total_games', models.PositiveIntegerField(default=0)),
                ('done_games', models.PositiveIntegerField(default=0)),
                ('current_game', models.CharField(blank=True, default='', max_length=255)),
                ('params', models.JSONField(blank=True, default=dict)),
                ('summary', models.JSONField(blank=True, default=dict)),
                ('log_tail', models.TextField(blank=True, default='')),
                ('error', models.TextField(blank=True, default='')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
    ]
