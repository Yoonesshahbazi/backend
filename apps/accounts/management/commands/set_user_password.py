"""Set a site user's password from CLI (admin / deploy recovery)."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError

User = get_user_model()


class Command(BaseCommand):
    help = 'Set password for a registered site user by username.'

    def add_arguments(self, parser):
        parser.add_argument('username', type=str)
        parser.add_argument('password', type=str)

    def handle(self, *args, **options):
        username = (options['username'] or '').strip()
        password = options['password'] or ''
        if len(password) < 6:
            raise CommandError('Password must be at least 6 characters.')
        user = User.objects.filter(username__iexact=username).first()
        if not user:
            raise CommandError(f'User not found: {username}')
        user.set_password(password)
        user.save()
        self.stdout.write(self.style.SUCCESS(f'Password updated for {user.username}'))
