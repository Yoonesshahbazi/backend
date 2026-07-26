from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('common', '0001_site_page'),
    ]

    operations = [
        migrations.CreateModel(
            name='TrustedSite',
            fields=[
                ('id', models.SlugField(max_length=64, primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=120)),
                ('name_fa', models.CharField(blank=True, max_length=120)),
                ('url', models.URLField()),
                ('feed_url', models.URLField(blank=True, help_text='RSS/Atom feed URL (preferred for crawl)')),
                ('is_active', models.BooleanField(default=True)),
                ('sort_order', models.PositiveSmallIntegerField(default=0)),
                ('last_crawled_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
            ],
            options={
                'verbose_name': 'trusted site',
                'verbose_name_plural': 'trusted sites',
                'ordering': ['sort_order', 'name'],
            },
        ),
        migrations.CreateModel(
            name='BlogPost',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('slug', models.SlugField(max_length=220, unique=True)),
                ('source_url', models.URLField(max_length=1000, unique=True)),
                ('title', models.CharField(blank=True, help_text='Original title', max_length=400)),
                ('title_fa', models.CharField(max_length=400)),
                ('excerpt', models.TextField(blank=True)),
                ('excerpt_fa', models.TextField(blank=True)),
                ('body', models.TextField(blank=True)),
                ('body_fa', models.TextField(blank=True)),
                ('cover_image', models.URLField(blank=True, max_length=1000)),
                ('published_at', models.DateTimeField(blank=True, null=True)),
                ('is_published', models.BooleanField(default=True)),
                ('crawled_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('trusted_site', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name='posts', to='common.trustedsite')),
            ],
            options={
                'verbose_name': 'blog post',
                'verbose_name_plural': 'blog posts',
                'ordering': ['-published_at', '-crawled_at'],
            },
        ),
        migrations.AddIndex(
            model_name='blogpost',
            index=models.Index(fields=['-published_at', 'is_published'], name='common_blog_publish_idx'),
        ),
    ]
