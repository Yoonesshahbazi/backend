"""Catalog search normalize + match helpers."""
from __future__ import annotations

from django.test import TestCase, override_settings

from apps.catalog.models import Game
from apps.catalog.search import (
    normalize_search_query,
    prepare_search_query,
    search_games_queryset,
)
from rest_framework.test import APIClient


class NormalizeSearchQueryTests(TestCase):
    def test_folds_persian_digits_and_yeh(self):
        self.assertEqual(normalize_search_query('اسپایدرمن ۲'), 'اسپایدرمن 2')
        self.assertEqual(normalize_search_query('فيفا'), 'فیفا')
        self.assertEqual(normalize_search_query('  FC   25  '), 'FC 25')
        self.assertEqual(normalize_search_query('جی‌تی‌ای ۶'), 'جی تی ای 6')

    def test_prepare_splits_glued_franchise_years(self):
        self.assertEqual(prepare_search_query('gta5'), 'gta 5')
        self.assertEqual(prepare_search_query('fc27'), 'fc 27')
        self.assertEqual(prepare_search_query('جی‌تی‌ای ۶'), 'gta 6')
        self.assertEqual(prepare_search_query('rdr2'), 'rdr 2')


@override_settings(SECURE_SSL_REDIRECT=False, SECURE_HSTS_SECONDS=0)
class GameSearchApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        Game.objects.create(
            id='ps-fc-25',
            title='EA Sports FC 25',
            title_fa='اف سی ۲۵',
            console='playstation',
            platforms=['ps5'],
        )
        Game.objects.create(
            id='ps-halo-noise',
            title='Something Else',
            title_fa='چیز دیگر',
            console='playstation',
            platforms=['ps5'],
        )

    def test_persian_digit_query_finds_latin_title_year(self):
        # title_fa has Persian ۲۵; normalize query "25" should still match via title
        res = self.client.get('/api/v1/games/search/', {'q': 'اف سی 25'})
        self.assertEqual(res.status_code, 200)
        ids = [r['id'] for r in res.json().get('results', [])]
        self.assertIn('ps-fc-25', ids)

    def test_fifa_alias_finds_fc(self):
        res = self.client.get('/api/v1/games/search/', {'q': 'فیفا 25'})
        self.assertEqual(res.status_code, 200)
        ids = [r['id'] for r in res.json().get('results', [])]
        self.assertIn('ps-fc-25', ids)

    def test_fc27_compact_query_finds_fc_27(self):
        Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
        )
        Game.objects.create(
            id='ps-fc27-standard-edition',
            title='EA Sports FC 27 Standard Edition',
            title_fa='فیفا ۲۷ استاندارد',
            console='playstation',
            platforms=['ps5'],
        )
        qs = search_games_queryset(Game.objects.all(), 'fc27')
        ids = list(qs.values_list('id', flat=True))
        self.assertEqual(ids, ['ps-ea-fc-27'])

    def test_fc27_search_excludes_ufc_noise(self):
        Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
        )
        Game.objects.create(
            id='ps-ufc-5',
            title='UFC 5',
            title_fa='یو اف سی ۵',
            console='playstation',
            platforms=['ps5'],
        )
        ids = list(
            search_games_queryset(Game.objects.all(), 'fc 27').values_list('id', flat=True)
        )
        self.assertEqual(ids, ['ps-ea-fc-27'])
        self.assertNotIn('ps-ufc-5', ids)

    def test_relevance_prefers_exactish_title(self):
        Game.objects.create(
            id='ps-fc',
            title='FC',
            title_fa='اف سی',
            console='playstation',
            platforms=['ps5'],
        )
        qs = search_games_queryset(Game.objects.all(), 'FC')
        ids = list(qs.values_list('id', flat=True))
        self.assertEqual(ids[0], 'ps-fc')

    def test_gta5_does_not_return_gta6(self):
        Game.objects.create(
            id='ps-gta6',
            title='GTA 6',
            title_fa='جی‌تی‌ای ۶',
            console='playstation',
            platforms=['ps5'],
        )
        Game.objects.create(
            id='ps-grand-theft-auto-v',
            title='Grand Theft Auto V',
            title_fa='جی‌تی‌ای ۵',
            console='playstation',
            platforms=['ps5'],
        )
        for q in ('gta 5', 'gta5', 'GTA V'):
            ids = list(search_games_queryset(Game.objects.all(), q).values_list('id', flat=True))
            self.assertIn('ps-grand-theft-auto-v', ids, q)
            self.assertNotIn('ps-gta6', ids, q)

    def test_fifa_27_does_not_return_fc_25(self):
        Game.objects.create(
            id='ps-ea-fc-27',
            title='EA Sports FC 27',
            title_fa='فیفا ۲۷',
            console='playstation',
            platforms=['ps5'],
        )
        ids = list(
            search_games_queryset(Game.objects.all(), 'فیفا 27').values_list(
                'id', flat=True
            )
        )
        self.assertIn('ps-ea-fc-27', ids)
        self.assertNotIn('ps-fc-25', ids)
        compact = list(
            search_games_queryset(Game.objects.all(), 'fc27').values_list(
                'id', flat=True
            )
        )
        self.assertIn('ps-ea-fc-27', compact)
        self.assertNotIn('ps-fc-25', compact)

    def test_rdr_alias_finds_red_dead(self):
        Game.objects.create(
            id='ps-red-dead-redemption-2',
            title='Red Dead Redemption 2',
            title_fa='رد دد ریدمپشن ۲',
            console='playstation',
            platforms=['ps5'],
        )
        ids = list(
            search_games_queryset(Game.objects.all(), 'rdr').values_list(
                'id', flat=True
            )
        )
        self.assertIn('ps-red-dead-redemption-2', ids)

    def test_search_finds_game_without_channel_offers(self):
        Game.objects.create(
            id='ps-elden-ring',
            title='Elden Ring',
            title_fa='الدن رینگ',
            console='playstation',
            platforms=['ps5'],
        )
        res = self.client.get(
            '/api/v1/games/search/',
            {'q': 'elden', 'store_kind': 'online'},
        )
        self.assertEqual(res.status_code, 200)
        ids = [r['id'] for r in res.json().get('results', [])]
        self.assertIn('ps-elden-ring', ids)
