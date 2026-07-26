import secrets
import string

from django.conf import settings
from django.db import models

AVATAR_PATHS = tuple(f'/avatars/avatar-{i:02d}.png' for i in range(1, 11))


def random_avatar_path() -> str:
    return secrets.choice(AVATAR_PATHS)


def generate_referral_code(length: int = 8) -> str:
    alphabet = string.ascii_lowercase + string.digits
    for _ in range(40):
        code = ''.join(secrets.choice(alphabet) for _ in range(length))
        if not Profile.objects.filter(referral_code=code).exists():
            return code
    return secrets.token_hex(6)


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='profile',
    )
    phone = models.CharField(max_length=20, unique=True)
    avatar = models.CharField(
        max_length=128,
        blank=True,
        default='',
        help_text='مسیر نسبی آواتار روی فرانت، مثلاً /avatars/avatar-01.png',
    )
    referral_code = models.CharField(max_length=16, unique=True, blank=True, null=True)
    referred_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='referrals',
    )

    def __str__(self):
        return f'{self.user.username} ({self.phone})'

    def ensure_defaults(self):
        changed = []
        if not self.avatar:
            self.avatar = random_avatar_path()
            changed.append('avatar')
        if not self.referral_code:
            self.referral_code = generate_referral_code()
            changed.append('referral_code')
        if changed:
            self.save(update_fields=[*changed])
        return self
