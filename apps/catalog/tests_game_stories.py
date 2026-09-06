from unittest.mock import patch

from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.catalog.game_stories import (
    CURATED_GAME_STORY_IDS,
    GAME_STORIES,
    ensure_game_stories,
    get_game_story,
    is_curated_game_story,
    story_pillar_slug,
)
from apps.catalog.models import Game
from apps.catalog.services_descriptions import (
    apply_game_description,
    needs_description_refresh,
)


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class GameStoriesModuleTests(TestCase):
    def test_all_wave1_games_have_story_and_pillar(self):
        self.assertEqual(len(GAME_STORIES), 10)
        for row in GAME_STORIES:
            self.assertTrue(row.story_fa.strip())
            self.assertTrue(row.pillar_slug.strip())
            self.assertLessEqual(len(row.story_fa), 900)

    def test_bf6_story_mentions_pax_armata_without_spoilers(self):
        story = get_game_story('ps-battlefield-6')
        self.assertIsNotNone(story)
        text = story.story_fa.lower()
        self.assertIn('pax armata', text)
        self.assertIn('۲۰۲۷', story.story_fa)
        self.assertNotIn('پایان', story.story_fa)

    def test_curated_ids_match_stories(self):
        self.assertEqual(CURATED_GAME_STORY_IDS, frozenset(s.game_id for s in GAME_STORIES))
        self.assertTrue(is_curated_game_story('ps-gta6'))
        self.assertFalse(is_curated_game_story('ps-random-game'))

    def test_story_pillar_slug_lookup(self):
        self.assertEqual(
            story_pillar_slug('ps-battlefield-6'),
            'gheymat-account-battlefield-6',
        )
        self.assertEqual(
            story_pillar_slug('ps-the-blood-of-dawnwalker'),
            'barrasi-the-blood-of-dawnwalker',
        )
        self.assertEqual(story_pillar_slug('ps-unknown'), '')

    def test_dawnwalker_story_is_spoiler_safe(self):
        story = get_game_story('ps-the-blood-of-dawnwalker')
        self.assertIsNotNone(story)
        self.assertIn('Coen', story.story_fa)
        self.assertIn('سی روز', story.story_fa)
        self.assertNotIn('Xanthe', story.story_fa)


class GameStorySeedTests(TestCase):
    def setUp(self):
        for row in GAME_STORIES:
            Game.objects.get_or_create(
                id=row.game_id,
                defaults={
                    'title': row.game_id,
                    'title_fa': row.game_id,
                    'console': 'playstation',
                    'platforms': ['ps5'],
                },
            )

    def test_ensure_game_stories_updates_placeholder(self):
        game = Game.objects.get(pk='ps-battlefield-6')
        game.description = 'توضیحات به‌زودی'
        game.save(update_fields=['description'])

        summary = ensure_game_stories(game_id='ps-battlefield-6')
        self.assertEqual(summary['updated'], 1)

        game.refresh_from_db()
        self.assertIn('Pax Armata', game.description)

    def test_ensure_game_stories_skips_when_already_curated(self):
        story = get_game_story('ps-gta6')
        game = Game.objects.get(pk='ps-gta6')
        game.description = story.story_fa
        game.save(update_fields=['description'])

        summary = ensure_game_stories(game_id='ps-gta6')
        self.assertEqual(summary['updated'], 0)
        self.assertEqual(summary['skipped'], 1)

    def test_ensure_game_stories_force_overwrites(self):
        game = Game.objects.get(pk='ps-ea-fc-27')
        game.description = 'blurb قدیمی استور'
        game.save(update_fields=['description'])

        summary = ensure_game_stories(game_id='ps-ea-fc-27', force=True)
        self.assertEqual(summary['updated'], 1)
        game.refresh_from_db()
        self.assertIn('Career', game.description)


class CuratedDescriptionGuardTests(TestCase):
    def setUp(self):
        self.game = Game.objects.create(
            id='ps-battlefield-6',
            title='Battlefield 6',
            title_fa='بتلفیلد ۶',
            console='playstation',
            platforms=['ps5'],
            description='blurb استور که نباید جایگزین شود',
        )

    def test_needs_description_refresh_skips_curated(self):
        self.assertFalse(needs_description_refresh(self.game))
        self.assertFalse(needs_description_refresh(self.game, force=True))
        self.assertTrue(
            needs_description_refresh(self.game, force=True, include_curated=True)
        )

    @patch('apps.catalog.services_descriptions.resolve_game_description')
    def test_apply_game_description_keeps_curated(self, resolve_mock):
        result = apply_game_description(self.game, force=True)
        self.assertEqual(result['reason'], 'kept')
        resolve_mock.assert_not_called()
        self.game.refresh_from_db()
        self.assertEqual(self.game.description, 'blurb استور که نباید جایگزین شود')


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class GameStoryApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Game.objects.create(
            id='ps-battlefield-6',
            title='Battlefield 6',
            title_fa='بتلفیلد ۶',
            console='playstation',
            platforms=['ps5'],
            description=get_game_story('ps-battlefield-6').story_fa,
        )

    def test_game_detail_exposes_story_pillar_slug(self):
        res = self.client.get('/api/v1/games/ps-battlefield-6/')
        self.assertEqual(res.status_code, 200)
        body = res.json()
        self.assertEqual(body.get('storyPillarSlug'), 'gheymat-account-battlefield-6')
        self.assertIn('Pax Armata', body.get('description') or '')
