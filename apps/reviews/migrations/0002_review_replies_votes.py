# Generated manually for game-scoped reviews, replies, and votes

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('reviews', '0001_initial'),
        ('catalog', '0001_initial'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='storereview',
            name='rating',
            field=models.PositiveSmallIntegerField(blank=True, default=0),
        ),
        migrations.AddField(
            model_name='storereview',
            name='game',
            field=models.ForeignKey(
                blank=True,
                help_text='بازی مورد بحث؛ برای نظرات قدیمی ممکن است خالی باشد.',
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='reviews',
                to='catalog.game',
            ),
        ),
        migrations.AddField(
            model_name='storereview',
            name='user',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='reviews',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name='storereview',
            name='parent',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='replies',
                to='reviews.storereview',
            ),
        ),
        migrations.AddField(
            model_name='storereview',
            name='likes_count',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddField(
            model_name='storereview',
            name='dislikes_count',
            field=models.PositiveIntegerField(default=0),
        ),
        migrations.AddIndex(
            model_name='storereview',
            index=models.Index(
                fields=['game', 'is_published', '-created_at'],
                name='reviews_sto_game_id_pub_idx',
            ),
        ),
        migrations.AddIndex(
            model_name='storereview',
            index=models.Index(
                fields=['parent', '-created_at'],
                name='reviews_sto_parent_created_idx',
            ),
        ),
        migrations.CreateModel(
            name='ReviewVote',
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
                (
                    'vote',
                    models.SmallIntegerField(
                        choices=[(1, 'like'), (-1, 'dislike')],
                    ),
                ),
                ('visitor_key', models.CharField(db_index=True, max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                (
                    'review',
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name='votes',
                        to='reviews.storereview',
                    ),
                ),
                (
                    'user',
                    models.ForeignKey(
                        blank=True,
                        null=True,
                        on_delete=django.db.models.deletion.SET_NULL,
                        related_name='review_votes',
                        to=settings.AUTH_USER_MODEL,
                    ),
                ),
            ],
            options={
                'indexes': [
                    models.Index(
                        fields=['review', 'vote'],
                        name='reviews_rev_review__vote_idx',
                    ),
                ],
                'unique_together': {('review', 'visitor_key')},
            },
        ),
    ]
