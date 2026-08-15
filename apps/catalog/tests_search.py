"""Catalog search normalize + match helpers."""
from __future__ import annotations

from django.test import TestCase, override_settings

from apps.catalog.models import Game
from apps.catalog.search import normalize_search_query, search_games_queryset
from rest_framework.test import APIClient


class NormalizeSearchQueryTests(TestCase):
    def test_folds_persian_digits_and_yeh(self):
        self.assertEqual(normalize_search_query('اسپایدرمن ۲'), 'اسپایدرمن 2')
        self.assertEqual(normalize_search_query('فيفا'), 'فیفا')
        self.assertEqual(normalize_search_query('  FC   25  '), 'FC 25')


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
        qs = search_games_queryset(Game.objects.all(), 'fc27')
        self.assertIn('ps-ea-fc-27', list(qs.values_list('id', flat=True)))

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
