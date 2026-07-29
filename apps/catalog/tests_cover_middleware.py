"""Tests for version-aware cover matching and post-crawl cover middleware."""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from apps.catalog.cover_middleware import (
    after_game_persisted,
    audit_cover,
    needs_cover_resolve,
    record_cover_asset,
    resolve_and_store_cover,
)
from apps.catalog.models import CoverStatus, Game
from apps.catalog.management.commands.fetch_game_covers import (
    search_titles_for,
    strip_trailing_edition,
)
from apps.catalog.services_cover_fetch import (
    STEAM_ACCEPT_SCORE,
    _steam_score,
    cover_titles_compatible,
    steam_cover_candidates,
)


class CoverVersionMatchTests(SimpleTestCase):
    def test_fc_year_mismatch_rejected(self):
        self.assertFalse(
            cover_titles_compatible('EA Sports FC 27', 'EA Sports FC 25')
        )
        self.assertLess(
            _steam_score('EA Sports FC 27', 'EA Sports FC 25'), STEAM_ACCEPT_SCORE
        )

    def test_fc_year_exact_accepted(self):
        self.assertTrue(
            cover_titles_compatible('EA Sports FC 27', 'EA Sports FC 27')
        )
        self.assertGreaterEqual(
            _steam_score('EA Sports FC 27', 'EA Sports FC 27'), STEAM_ACCEPT_SCORE
        )

    def test_black_ops_sequel_mismatch_rejected(self):
        self.assertFalse(
            cover_titles_compatible(
                'Call of Duty: Black Ops 2',
                'Call of Duty: Black Ops 3',
            )
        )
        self.assertLess(
            _steam_score(
                'Call of Duty: Black Ops 2',
                'Call of Duty: Black Ops 3',
            ),
            STEAM_ACCEPT_SCORE,
        )

    def test_black_ops_exact_accepted(self):
        self.assertTrue(
            cover_titles_compatible(
                'Call of Duty: Black Ops 2',
                'Call of Duty®: Black Ops II',
            )
        )

    def test_nba_2k_cover_year_mismatch(self):
        self.assertFalse(cover_titles_compatible('NBA 2K26', 'NBA 2K25'))
        self.assertTrue(cover_titles_compatible('NBA 2K26', 'NBA 2K26'))

    def test_modern_warfare_cover_asymmetric(self):
        self.assertFalse(
            cover_titles_compatible(
                'Call of Duty Modern Warfare 4',
                'Call of Duty Modern Warfare',
            )
        )
        self.assertFalse(
            cover_titles_compatible(
                'Call of Duty Modern Warfare 4',
                'Call of Duty Modern Warfare III',
            )
        )

    def test_black_ops_7_vs_cold_war_cover(self):
        self.assertFalse(
            cover_titles_compatible(
                'Call of Duty Black Ops 7',
                'Call of Duty Black Ops Cold War',
            )
        )


class SteamPortraitPriorityTests(SimpleTestCase):
    @patch('apps.catalog.services_cover_fetch._http_get_json', side_effect=Exception('offline'))
    def test_library_portrait_before_header(self, _mock_http):
        urls = steam_cover_candidates('782330', tiny_image='', deadline=1e18)
        self.assertTrue(urls)
        self.assertIn('library_600x900_2x.jpg', urls[0])
        header_idxs = [i for i, u in enumerate(urls) if u.endswith('/header.jpg')]
        portrait_idxs = [
            i for i, u in enumerate(urls) if 'library_600x900' in u
        ]
        self.assertTrue(portrait_idxs)
        if header_idxs:
            self.assertLess(min(portrait_idxs), min(header_idxs))


class SearchTitlesOrderTests(SimpleTestCase):
    def test_exact_title_before_safe_alias(self):
        game = SimpleNamespace(
            id='ps-wwe-2k26-standard-edition',
            title='WWE 2K26 Standard Edition',
        )
        titles = search_titles_for(game)
        self.assertEqual(titles[0], 'WWE 2K26 Standard Edition')
        # Year-changing fallbacks removed — must not suggest 2K25/24 for 2K26
        self.assertNotIn('WWE 2K25', titles)
        self.assertNotIn('WWE 2K24', titles)

    def test_no_mw3_fallback_for_mw4(self):
        game = SimpleNamespace(
            id='ps-call-of-duty-modern-warfare-4-2026',
            title='Call of Duty Modern Warfare 4 2026',
        )
        titles = search_titles_for(game)
        self.assertEqual(titles[0], game.title)
        self.assertNotIn('Call of Duty Modern Warfare III', titles)

    def test_safe_alias_after_exact(self):
        game = SimpleNamespace(id='ps-ea-fc-27', title='EA Sports FC 27')
        titles = search_titles_for(game)
        self.assertEqual(titles[0], 'EA Sports FC 27')
        self.assertIn('FC 27', titles)

    def test_edition_suffix_strip_keeps_version(self):
        cases = {
            'NBA 2K25 All-Star Edition': 'NBA 2K25',
            'NBA 2K25 Hall of Fame Edition': 'NBA 2K25',
            'Mortal Shell Enhanced Edition': 'Mortal Shell',
            'Control Ultimate Edition': 'Control',
            'Call of Duty Modern Warfare 4 Vault Edition': (
                'Call of Duty Modern Warfare 4'
            ),
            'Call of Duty Modern Warfare III Cross-Gen Bundle': (
                'Call of Duty Modern Warfare III'
            ),
        }
        for raw, expected in cases.items():
            self.assertEqual(strip_trailing_edition(raw), expected, raw)

    def test_edition_strip_leaves_plain_titles(self):
        for raw in ('Mafia Trilogy', 'EA Sports FC 27', 'Control'):
            self.assertEqual(strip_trailing_edition(raw), raw)


class CoverMiddlewareTests(TestCase):
    def _game(self, gid, cover, title='Control'):
        return Game.objects.create(
            id=gid,
            title=title,
            title_fa=title,
            console='playstation',
            platforms=['ps5'],
            cover=cover,
        )

    def test_needs_resolve_empty_and_promo(self):
        self.assertTrue(needs_cover_resolve(self._game('ps-a', '')))
        self.assertTrue(
            needs_cover_resolve(self._game('ps-b', '/media/covers/tg-abc.webp'))
        )
        self.assertFalse(
            needs_cover_resolve(self._game('ps-c', '/covers/ps-control.jpg'))
        )

    def test_needs_resolve_skips_durable_admin_media(self):
        admin = self._game('ps-d', '/media/uploads/ps-control-abc.webp')
        with patch(
            'apps.catalog.cover_middleware.is_durable_media', return_value=True
        ), patch(
            'apps.catalog.cover_middleware.is_ephemeral_media_url',
            return_value=False,
        ):
            self.assertFalse(needs_cover_resolve(admin))

    def test_needs_resolve_repairs_wrong_cover_automatically(self):
        game = self._game('ps-e', '/media/covers/x.webp', title='NBA 2K26')
        record_cover_asset(
            game,
            path=game.cover,
            source='ps_store',
            source_title='NBA 2K25',
            source_url='https://image.api.playstation.com/nba2k25.png',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        self.assertTrue(needs_cover_resolve(game))

    def test_needs_resolve_backs_off_after_a_failed_repair(self):
        game = self._game('ps-f', '/media/covers/y.webp', title='NBA 2K26')
        record_cover_asset(
            game,
            path=game.cover,
            source='ps_store',
            source_title='NBA 2K25',
            source_url='https://image.api.playstation.com/nba2k25.png',
            status=CoverStatus.REJECTED,
            reason='no_candidate',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        self.assertFalse(needs_cover_resolve(game))
        self.assertTrue(needs_cover_resolve(game, cooldown_hours=0))

    @patch('apps.catalog.cover_middleware.enqueue_game_cover_remote')
    def test_after_game_persisted_enqueues_when_empty(self, mock_enqueue):
        self._game('ps-control', '')
        mock_enqueue.return_value = True
        self.assertTrue(after_game_persisted('ps-control'))
        mock_enqueue.assert_called_once_with('ps-control')

    @patch('apps.catalog.cover_middleware.enqueue_game_cover_remote')
    def test_after_game_persisted_skips_good_static(self, mock_enqueue):
        self._game('ps-control', '/covers/ps-control.jpg')
        self.assertFalse(after_game_persisted('ps-control'))
        mock_enqueue.assert_not_called()


class CoverAuditTests(TestCase):
    """audit_cover must pass correct art and flag only the wrong/missing ones."""

    def _game(self, gid, title, cover, console='playstation'):
        return Game.objects.create(
            id=gid,
            title=title,
            title_fa=title,
            console=console,
            platforms=['ps5'],
            cover=cover,
        )

    def test_passes_matching_provenance(self):
        game = self._game('ps-nba-2k26', 'NBA 2K26', '/media/covers/nba-1.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='ps_store',
            source_title='NBA 2K26',
            source_url='https://image.api.playstation.com/nba2k26.png',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        self.assertEqual(audit_cover(game)['status'], 'verified')

    def test_legacy_title_without_fetched_file_stays_unverified(self):
        game = self._game('ps-mw2-legacy', 'Control', '/media/covers/old.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='steam',
            source_title='Control',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        state = audit_cover(game)
        self.assertEqual(state['status'], 'unverified')
        self.assertEqual(state['reason'], 'legacy_provenance')

    def test_flags_wrong_year_provenance(self):
        game = self._game('ps-nba-2k26b', 'NBA 2K26', '/media/covers/nba-2.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='ps_store',
            source_title='NBA 2K25',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        state = audit_cover(game)
        self.assertEqual(state['status'], 'wrong')
        self.assertIn('nba', state['reason'])

    def test_flags_landscape_art_as_low_quality(self):
        game = self._game('ps-control-x', 'Control', '/media/covers/control.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='steam',
            source_title='Control',
            width=920,
            height=430,
        )
        game.refresh_from_db()
        state = audit_cover(game)
        self.assertEqual(state['status'], 'low_quality')
        self.assertIn('landscape_art', state['reason'])

    def test_flags_empty_and_promo_covers(self):
        empty = self._game('ps-empty', 'Empty Game', '')
        promo = self._game('ps-promo', 'Promo Game', '/media/covers/tg-abc.webp')
        self.assertEqual(audit_cover(empty)['status'], 'missing')
        self.assertEqual(audit_cover(promo)['status'], 'missing')

    def test_unverified_cover_is_left_alone(self):
        game = self._game('ps-static', 'Static Game', '/covers/ps-static.jpg')
        state = audit_cover(game)
        self.assertEqual(state['status'], 'unverified')

    def test_failed_repair_keeps_known_provenance(self):
        game = self._game('ps-mw2', 'Call of Duty Modern Warfare II', '/media/a.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='steam',
            source_title='Call of Duty Modern Warfare',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        self.assertEqual(audit_cover(game)['status'], 'wrong')

        with patch(
            'apps.catalog.cover_middleware.build_cover_candidates', return_value=[]
        ), patch(
            'apps.catalog.cover_middleware.inherit_sibling_cover',
            return_value={'ok': False, 'reason': 'no_sibling'},
        ):
            resolve_and_store_cover(game, force=True)

        game.refresh_from_db()
        self.assertEqual(audit_cover(game)['status'], 'wrong')

    def test_resolve_skips_correct_cover(self):
        game = self._game('ps-skip', 'Control', '/media/covers/control-ok.webp')
        record_cover_asset(
            game,
            path=game.cover,
            source='ps_store',
            source_title='Control',
            source_url='https://image.api.playstation.com/control.png',
            width=600,
            height=900,
        )
        game.refresh_from_db()
        with patch(
            'apps.catalog.cover_middleware.build_cover_candidates'
        ) as mock_build:
            result = resolve_and_store_cover(game)
        self.assertTrue(result['ok'])
        self.assertEqual(result['skipped'], 'verified')
        mock_build.assert_not_called()


class InheritVersionGuardTests(SimpleTestCase):
    def test_lookup_rejects_version_mismatched_donor(self):
        from apps.catalog.services_covers import lookup_inheritable_cover

        game = SimpleNamespace(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='',
            console='playstation',
        )
        by_key = {
            'playstation:ea sports fc': (
                '/covers/ps-ea-fc-25.jpg',
                'EA Sports FC 25',
            )
        }
        by_slug = {}
        self.assertEqual(
            lookup_inheritable_cover(game, by_key=by_key, by_slug=by_slug),
            '',
        )

    def test_lookup_accepts_same_version_donor(self):
        from apps.catalog.services_covers import lookup_inheritable_cover

        game = SimpleNamespace(
            id='ps-ea-fc-27-ultimate',
            title='EA Sports FC 27 Ultimate Edition',
            title_fa='',
            console='playstation',
        )
        by_key = {
            'playstation:ea sports fc 27': (
                '/covers/ps-ea-fc-27.jpg',
                'EA Sports FC 27',
            )
        }
        by_slug = {}
        self.assertEqual(
            lookup_inheritable_cover(game, by_key=by_key, by_slug=by_slug),
            '/covers/ps-ea-fc-27.jpg',
        )
