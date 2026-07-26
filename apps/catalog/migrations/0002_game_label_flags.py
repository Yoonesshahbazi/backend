from django.db import migrations, models


def add_label_columns(apps, schema_editor):
    """Columns may already exist from earlier partial deploys."""
    with schema_editor.connection.cursor() as cursor:
        if schema_editor.connection.vendor == 'postgresql':
            for col in ('popular', 'good_value', 'newest'):
                cursor.execute(
                    f'ALTER TABLE catalog_game '
                    f'ADD COLUMN IF NOT EXISTS {col} boolean NOT NULL DEFAULT false'
                )
                cursor.execute(
                    f'CREATE INDEX IF NOT EXISTS catalog_game_{col}_idx '
                    f'ON catalog_game ({col})'
                )
        else:
            for col in ('popular', 'good_value', 'newest'):
                try:
                    cursor.execute(
                        f'ALTER TABLE catalog_game '
                        f'ADD COLUMN {col} bool NOT NULL DEFAULT 0'
                    )
                except Exception:
                    pass


class Migration(migrations.Migration):

    dependencies = [
        ('catalog', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            state_operations=[
                migrations.AddField(
                    model_name='game',
                    name='good_value',
                    field=models.BooleanField(db_index=True, default=False),
                ),
                migrations.AddField(
                    model_name='game',
                    name='newest',
                    field=models.BooleanField(db_index=True, default=False),
                ),
                migrations.AddField(
                    model_name='game',
                    name='popular',
                    field=models.BooleanField(db_index=True, default=False),
                ),
            ],
            database_operations=[
                migrations.RunPython(add_label_columns, migrations.RunPython.noop),
            ],
        ),
    ]
