from django.test import SimpleTestCase, TestCase

from apps.catalog.models import Game
from apps.catalog.services_titles import (
    ensure_game_title_fa,
    has_persian_script,
    known_title_fa,
    resolve_title_fa,
    transliterate_title_fa,
)


class TitleFaHelpersTests(SimpleTestCase):
    def test_has_persian_script(self):
        self.assertTrue(has_persian_script('اسپایدرمن ۲'))
        self.assertFalse(has_persian_script("Marvel's Spider-Man 2"))
        self.assertFalse(has_persian_script(''))

    def test_known_map(self):
        self.assertEqual(known_title_fa("Marvel's Spider-Man 2"), 'مارولز اسپایدرمن ۲')
        self.assertEqual(known_title_fa('FC 25'), 'اف‌سی ۲۵')
        self.assertEqual(known_title_fa('EA Sports FC 27'), 'فیفا ۲۷')
        self.assertEqual(known_title_fa('FC 27'), 'فیفا ۲۷')
        self.assertEqual(known_title_fa('Stellar Blade'), 'استلار بلید')

    def test_resolve_keeps_persian(self):
        out = resolve_title_fa('Spider-Man 2', 'اسپایدرمن ۲')
        self.assertEqual(out, 'اسپایدرمن ۲')

    def test_resolve_uses_known(self):
        out = resolve_title_fa('Astro Bot', 'Astro Bot')
        self.assertEqual(out, 'آسترو بات')

    def test_stellar_blade_title_fa(self):
        self.assertEqual(resolve_title_fa('Stellar Blade', ''), 'استلار بلید')
        self.assertEqual(
            resolve_title_fa('Stellar Blade Deluxe Edition', ''),
            'استلار بلید',
        )

    def test_word_dict_call_of_duty(self):
        out = resolve_title_fa('Call of Duty: Black Ops 2', '')
        self.assertEqual(out, 'کال آف دیوتی: بلک آپس ۲')
        self.assertTrue(has_persian_script(out))

    def test_word_dict_resident_evil(self):
        out = resolve_title_fa('Resident Evil Village', '')
        self.assertEqual(out, 'رزیدنت اویل ویلیج')

    def test_uncertain_unknown_word_stays_empty(self):
        result = transliterate_title_fa('Zeldax Obscure')
        self.assertEqual(result.title_fa, '')
        self.assertTrue(result.uncertain)
        self.assertIn('zeldax', result.unknown_tokens)

    def test_translate_flag_ignored_no_google(self):
        # Even with translate=True, unknown titles stay empty (no Google).
        out = resolve_title_fa('Some Obscure Game XYZ', '', translate=True)
        self.assertEqual(out, '')


class EnsureGameTitleFaTests(TestCase):
    def test_fills_from_dict(self):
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

    def test_force_clears_bad_and_refills(self):
        game = Game.objects.create(
            id='ps-cod-test',
            title='Call of Duty Black Ops 6',
            title_fa='کالل وف دوتی بلاک وپس ۶',
            console='playstation',
            platforms=['ps5'],
        )
        changed = ensure_game_title_fa(game, force=True, save=True)
        self.assertTrue(changed)
        game.refresh_from_db()
        self.assertEqual(game.title_fa, 'کال آف دیوتی بلک آپس ۶')

    def test_skips_when_already_persian_without_force(self):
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

    def test_uncertain_clears_title_fa(self):
        game = Game.objects.create(
            id='ps-obscure',
            title='Zeldax Obscure',
            title_fa='زهلدکس',
            console='playstation',
            platforms=['ps5'],
        )
        changed = ensure_game_title_fa(game, force=True, save=True)
        self.assertTrue(changed)
        game.refresh_from_db()
        self.assertEqual(game.title_fa, '')
