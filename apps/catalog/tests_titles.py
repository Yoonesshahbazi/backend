from unittest.mock import patch

from django.test import SimpleTestCase, TestCase

from apps.catalog.models import Game
from apps.catalog.services_titles import (
    ensure_game_title_fa,
    has_persian_script,
    known_title_fa,
    resolve_title_fa,
)


class TitleFaHelpersTests(SimpleTestCase):
    def test_has_persian_script(self):
        self.assertTrue(has_persian_script('اسپایدرمن ۲'))
        self.assertFalse(has_persian_script("Marvel's Spider-Man 2"))
        self.assertFalse(has_persian_script(''))

    def test_known_map(self):
        self.assertEqual(known_title_fa("Marvel's Spider-Man 2"), 'اسپایدرمن ۲')
        self.assertEqual(known_title_fa('FC 25'), 'اف سی ۲۵')

    def test_resolve_keeps_persian(self):
        out = resolve_title_fa('Spider-Man 2', 'اسپایدرمن ۲', translate=False)
        self.assertEqual(out, 'اسپایدرمن ۲')

    def test_resolve_uses_known_without_translate(self):
        out = resolve_title_fa('Astro Bot', 'Astro Bot', translate=False)
        self.assertEqual(out, 'آسترو بات')

    def test_phonetic_fallback_without_translate(self):
        from apps.catalog.services_titles import phonetic_title_fa

        out = resolve_title_fa('Zeldax', '', translate=False)
        self.assertTrue(has_persian_script(out))
        self.assertEqual(out, phonetic_title_fa('Zeldax'))

    @patch('apps.common.services_blog.translate_to_fa', return_value='عنوان فارسی تست')
    def test_resolve_translates_when_needed(self, _mock):
        out = resolve_title_fa('Some Obscure Game XYZ', '', translate=True)
        self.assertEqual(out, 'عنوان فارسی تست')
        self.assertTrue(has_persian_script(out))


class EnsureGameTitleFaTests(TestCase):
    def test_fills_latin_only_title_fa(self):
        game = Game.objects.create(
            id='ps-astro-test',
            title='Astro Bot',
            title_fa='Astro Bot',
            console='playstation',
            platforms=['ps5'],
        )
        changed = ensure_game_title_fa(game, save=True)
        self.assertTrue(changed)
        game.refresh_from_db()
        self.assertEqual(game.title_fa, 'آسترو بات')
        self.assertTrue(has_persian_script(game.title_fa))

    def test_skips_when_already_persian(self):
        game = Game.objects.create(
            id='ps-astro-ok',
            title='Astro Bot',
            title_fa='آسترو بات',
            console='playstation',
            platforms=['ps5'],
        )
        changed = ensure_game_title_fa(game, save=True)
        self.assertFalse(changed)
        game.refresh_from_db()
        self.assertEqual(game.title_fa, 'آسترو بات')
