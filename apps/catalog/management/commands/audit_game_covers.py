"""Audit game cover art and optionally re-fetch only the wrong ones.

  python manage.py audit_game_covers                 # report only
  python manage.py audit_game_covers --fix           # repair wrong/missing
  python manage.py audit_game_covers --game ps-nba-2k26 --fix --force
"""
from __future__ import annotations

from collections import Counter

from django.core.management.base import BaseCommand

from apps.catalog.cover_middleware import (
    audit_cover,
    resolve_and_store_cover,
    scan_stored_cover_quality,
)
from apps.catalog.models import Game

FIXABLE = {'missing', 'wrong', 'low_quality'}


class Command(BaseCommand):
    help = 'Report cover match/quality per game; --fix repairs the bad ones only'

    def add_arguments(self, parser):
        parser.add_argument('--game', type=str, help='Only one game id')
        parser.add_argument(
            '--fix',
            action='store_true',
            help='Re-resolve covers flagged wrong / missing / low quality',
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Re-resolve even when the current cover looks correct',
        )
        parser.add_argument(
            '--status',
            type=str,
            default='',
            help='Filter report by status (missing|wrong|low_quality|verified|unverified)',
        )
        parser.add_argument('--limit', type=int, default=0, help='Max games to touch')
        parser.add_argument(
            '--budget',
            type=float,
            default=45.0,
            help='Per-game remote budget in seconds',
        )
        parser.add_argument(
            '--verify-media',
            action='store_true',
            help='Re-resolve /media covers that have no provenance '
            '(hand-curated /covers files are never touched)',
        )
        parser.add_argument(
            '--scan-quality',
            action='store_true',
            help='Read stored /media covers and record their real dimensions',
        )
        parser.add_argument(
            '--clear-unfixable',
            action='store_true',
            help='Blank covers still flagged wrong after a failed repair '
            '(a wrong cover misleads buyers more than an empty one)',
        )

    def handle(self, *args, **options):
        qs = Game.objects.select_related('cover_asset').order_by('title')
        if options.get('game'):
            qs = qs.filter(pk=options['game'])

        wanted = (options.get('status') or '').strip()
        limit = int(options.get('limit') or 0)
        counts: Counter = Counter()
        touched = 0

        for game in qs.iterator():
            if options.get('scan_quality'):
                scan = scan_stored_cover_quality(game)
                if scan.get('reason') and not scan.get('ok'):
                    self.stdout.write(
                        f'scan         | {game.id} | {scan["reason"]}'
                    )
            state = audit_cover(game)
            status = state['status']
            counts[status] += 1
            if wanted and status != wanted:
                continue
            if status in FIXABLE or options.get('force'):
                self.stdout.write(
                    f'{status:<12} | {game.id} | {state.get("reason", "")} | '
                    f'{(state.get("source_title") or "")[:50]}'
                )
            verify_media = (
                options.get('verify_media')
                and status == 'unverified'
                and (game.cover or '').startswith('/media/')
            )
            if not options.get('fix'):
                continue
            if status not in FIXABLE and not options.get('force') and not verify_media:
                continue
            if limit and touched >= limit:
                continue

            touched += 1
            result = resolve_and_store_cover(
                game,
                force=True,
                budget_seconds=float(options.get('budget') or 45.0),
            )
            if result.get('ok') and result.get('path'):
                self.stdout.write(
                    self.style.SUCCESS(
                        f'  ✓ {game.id} → {result["path"]} '
                        f'({result.get("width")}x{result.get("height")}, '
                        f'{result.get("bytes")}B) via {result.get("source")}'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'  ! {game.id}: {result.get("reason")} '
                        f'@{result.get("stage", "")}'
                    )
                )
                if options.get('clear_unfixable') and status == 'wrong':
                    game.cover = ''
                    game.save(update_fields=['cover', 'updated_at'])
                    self.stdout.write(f'    cleared wrong cover for {game.id}')

        self.stdout.write('')
        for status, n in sorted(counts.items()):
            self.stdout.write(f'{status:<12} {n}')
        self.stdout.write(f'total        {sum(counts.values())}  fixed_attempts={touched}')
