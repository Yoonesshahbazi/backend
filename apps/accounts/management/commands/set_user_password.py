"""Set a site user's password (ops / admin handover)."""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from rest_framework.authtoken.models import Token

User = get_user_model()


class Command(BaseCommand):
    help = 'Set password for a registered customer and revoke existing tokens.'

    def add_arguments(self, parser):
        parser.add_argument('username', help='Site username (case-insensitive)')
        parser.add_argument('password', help='New password (min 6 chars)')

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
        Token.objects.filter(user=user).delete()
        self.stdout.write(self.style.SUCCESS(f'Password updated for {user.username}'))
