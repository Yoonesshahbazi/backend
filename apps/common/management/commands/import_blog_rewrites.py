import json
from html.parser import HTMLParser
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.common.models import BlogPost


ALLOWED_TAGS = {'p', 'h2', 'ul', 'ol', 'li', 'strong', 'em', 'a'}
ALLOWED_ATTRS = {
    'a': {'href', 'rel', 'target'},
    'p': {'class'},
    'h2': {'class'},
}


class _SafeArticleHtmlParser(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag not in ALLOWED_TAGS:
            raise ValueError(f'disallowed HTML tag: {tag}')
        allowed = ALLOWED_ATTRS.get(tag, set())
        for name, value in attrs:
            if name not in allowed:
                raise ValueError(f'disallowed attribute on {tag}: {name}')
            if name == 'href' and (value or '').strip().lower().startswith(
                ('javascript:', 'data:')
            ):
                raise ValueError('unsafe link URL')

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag not in ALLOWED_TAGS:
            raise ValueError(f'disallowed HTML tag: {tag}')

    def handle_entityref(self, name):
        return None

    def handle_charref(self, name):
        return None


def _load_rows(paths: list[str]) -> list[dict]:
    rows: list[dict] = []
    for raw_path in paths:
        path = Path(raw_path).expanduser()
        try:
            payload = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, json.JSONDecodeError) as exc:
            raise CommandError(f'cannot read {path}: {exc}') from exc
        if not isinstance(payload, list):
            raise CommandError(f'{path}: root must be a JSON array')
        rows.extend(payload)
    return rows


def _validate_rows(rows: list[dict]) -> list[dict[str, str]]:
    clean: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise CommandError(f'row {index}: must be an object')
        values = {}
        for key in ('slug', 'title_fa', 'excerpt_fa', 'body_fa'):
            value = row.get(key)
            if not isinstance(value, str) or not value.strip():
                raise CommandError(f'row {index}: {key} must be a non-empty string')
            values[key] = value.strip()
        slug = values['slug']
        if slug in seen:
            raise CommandError(f'duplicate slug: {slug}')
        if len(values['title_fa']) > 400:
            raise CommandError(f'{slug}: title_fa exceeds 400 characters')
        try:
            parser = _SafeArticleHtmlParser()
            parser.feed(values['body_fa'])
            parser.close()
        except ValueError as exc:
            raise CommandError(f'{slug}: {exc}') from exc
        seen.add(slug)
        clean.append(values)
    return clean


class Command(BaseCommand):
    help = 'Import reviewed Persian blog rewrites from one or more JSON files.'

    def add_arguments(self, parser):
        parser.add_argument('paths', nargs='+')
        parser.add_argument('--dry-run', action='store_true')
        parser.add_argument(
            '--unpublish',
            nargs='*',
            default=[],
            help='Existing low-value post slugs to hide after importing.',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        rows = _validate_rows(_load_rows(options['paths']))
        slugs = [row['slug'] for row in rows]
        posts = {
            post.slug: post
            for post in BlogPost.objects.select_for_update().filter(slug__in=slugs)
        }
        missing = [slug for slug in slugs if slug not in posts]
        if missing:
            raise CommandError(f'missing blog posts: {", ".join(missing)}')
        unpublish_slugs = list(dict.fromkeys(options['unpublish'] or []))
        existing_unpublish = set(
            BlogPost.objects.filter(slug__in=unpublish_slugs).values_list(
                'slug', flat=True
            )
        )
        missing_unpublish = [
            slug for slug in unpublish_slugs if slug not in existing_unpublish
        ]
        if missing_unpublish:
            raise CommandError(
                f'missing posts to unpublish: {", ".join(missing_unpublish)}'
            )

        if options['dry_run']:
            self.stdout.write(
                self.style.SUCCESS(
                    f'validated={len(rows)} updated=0 unpublished=0'
                )
            )
            transaction.set_rollback(True)
            return

        for row in rows:
            post = posts[row['slug']]
            post.title_fa = row['title_fa']
            post.excerpt_fa = row['excerpt_fa']
            post.body_fa = row['body_fa']
            post.save(
                update_fields=['title_fa', 'excerpt_fa', 'body_fa', 'updated_at']
            )
        unpublished = BlogPost.objects.filter(
            slug__in=unpublish_slugs, is_published=True
        ).update(is_published=False)
        self.stdout.write(
            self.style.SUCCESS(
                f'validated={len(rows)} updated={len(rows)} '
                f'unpublished={unpublished}'
            )
        )
