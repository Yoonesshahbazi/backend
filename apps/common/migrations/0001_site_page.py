from django.db import migrations, models


def seed_about(apps, schema_editor):
    SitePage = apps.get_model('common', 'SitePage')
    from apps.common.about_default import ABOUT_BODY_HTML, ABOUT_TITLE

    SitePage.objects.update_or_create(
        key='about',
        defaults={
            'title': ABOUT_TITLE,
            'body_html': ABOUT_BODY_HTML,
        },
    )


def unseed_about(apps, schema_editor):
    SitePage = apps.get_model('common', 'SitePage')
    SitePage.objects.filter(key='about').delete()


def create_sitepage_if_missing(apps, schema_editor):
    """Idempotent create — table may already exist from earlier deploys."""
    connection = schema_editor.connection
    with connection.cursor() as cursor:
        if connection.vendor == 'postgresql':
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS common_sitepage (
                    key varchar(64) NOT NULL PRIMARY KEY,
                    title varchar(200) NOT NULL,
                    body_html text NOT NULL,
                    updated_at timestamptz NOT NULL
                );
                """
            )
        else:
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS common_sitepage (
                    key varchar(64) NOT NULL PRIMARY KEY,
                    title varchar(200) NOT NULL,
                    body_html text NOT NULL,
                    updated_at datetime NOT NULL
                );
                """
            )


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.CreateModel(
                    name='SitePage',
                    fields=[
                        (
                            'key',
                            models.SlugField(
                                max_length=64, primary_key=True, serialize=False
                            ),
                        ),
                        ('title', models.CharField(max_length=200)),
                        (
                            'body_html',
                            models.TextField(
                                help_text='محتوای HTML صفحه. لینک‌ها را با تگ <a> بنویسید.',
                            ),
                        ),
                        ('updated_at', models.DateTimeField(auto_now=True)),
                    ],
                    options={
                        'verbose_name': 'site page',
                        'verbose_name_plural': 'site pages',
                        'ordering': ['key'],
                    },
                ),
            ],
            database_operations=[
                migrations.RunPython(
                    create_sitepage_if_missing, migrations.RunPython.noop
                ),
            ],
        ),
        migrations.RunPython(seed_about, unseed_about),
    ]
