import secrets
import string

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


AVATAR_PATHS = tuple(f'/avatars/avatar-{i:02d}.png' for i in range(1, 11))


def _code(length=8):
    alphabet = string.ascii_lowercase + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def backfill_profiles(apps, schema_editor):
    Profile = apps.get_model('accounts', 'Profile')
    used = set(
        Profile.objects.exclude(referral_code__isnull=True)
        .exclude(referral_code='')
        .values_list('referral_code', flat=True)
    )
    for profile in Profile.objects.all():
        updates = []
        if not profile.avatar:
            profile.avatar = secrets.choice(AVATAR_PATHS)
            updates.append('avatar')
        if not profile.referral_code:
            code = _code()
            while code in used:
                code = _code()
            used.add(code)
            profile.referral_code = code
            updates.append('referral_code')
        if updates:
            profile.save(update_fields=updates)


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('accounts', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='profile',
            name='avatar',
            field=models.CharField(
                blank=True,
                default='',
                help_text='مسیر نسبی آواتار روی فرانت، مثلاً /avatars/avatar-01.png',
                max_length=128,
            ),
        ),
        migrations.AddField(
            model_name='profile',
            name='referral_code',
            field=models.CharField(blank=True, max_length=16, null=True, unique=True),
        ),
        migrations.AddField(
            model_name='profile',
            name='referred_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='referrals',
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(backfill_profiles, migrations.RunPython.noop),
    ]
