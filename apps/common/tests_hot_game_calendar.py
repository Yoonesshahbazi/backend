from datetime import date, timedelta

from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework.test import APITestCase

from apps.common.hot_game_calendar import (
    CALENDAR_START,
    HOT_GAMES,
    this_week,
    upcoming_weeks,
    week_index_for,
)


class HotGameCalendarTests(SimpleTestCase):
    def test_roster_is_nine_named_titles(self):
        keys = [g['key'] for g in HOT_GAMES]
        self.assertEqual(len(keys), 9)
        self.assertEqual(
            keys,
            [
                'gta-vi',
                'battlefield-6',
                'black-ops-7',
                'mortal-kombat-1',
                'fc-27',
                'spiderman-2',
                're-requiem',
                'forza-horizon-6',
                'lego-batman-legacy',
            ],
        )

    def test_first_week_is_gta_and_battlefield(self):
        slots = this_week(CALENDAR_START)
        self.assertEqual(len(slots), 2)
        self.assertEqual(slots[0].key, 'gta-vi')
        self.assertEqual(slots[1].key, 'battlefield-6')
        self.assertTrue(slots[0].publishable)
        self.assertEqual(slots[0].game_path, '/game/ps-gta6')
        self.assertEqual(slots[0].blog_path, '/blog/gheymat-account-gta-6')

    def test_two_posts_per_week_and_even_coverage(self):
        seen = []
        for i in range(9):
            d = date(2026, 8, 17) + timedelta(weeks=i)
            self.assertEqual(week_index_for(d), i)
            slots = this_week(d)
            self.assertEqual(len(slots), 2)
            seen.extend(s.key for s in slots)
        self.assertEqual(len(seen), 18)
        for game in HOT_GAMES:
            self.assertEqual(seen.count(game['key']), 2, game['key'])

    def test_unlisted_titles_are_not_publishable(self):
        # Week 4 (0-based): games 8 and 0 → Lego Batman + GTA
        slots = this_week(date(2026, 9, 14))
        keys = [s.key for s in slots]
        self.assertIn('lego-batman-legacy', keys)
        lego = next(s for s in slots if s.key == 'lego-batman-legacy')
        self.assertFalse(lego.publishable)
        self.assertFalse(lego.in_catalog)
        gta = next(s for s in slots if s.key == 'gta-vi')
        self.assertTrue(gta.publishable)

    def test_angles_are_buyer_guides_not_news_recaps(self):
        banned = ('طبق گزارش', 'به نقل از', 'منبع خبر', 'IGN', 'Kotaku')
        for game in HOT_GAMES:
            text = game['angle']
            self.assertTrue(text.strip())
            for word in banned:
                self.assertNotIn(word, text)

    def test_upcoming_starts_this_week(self):
        rows = upcoming_weeks(3, d=CALENDAR_START)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[0][0].key, 'gta-vi')
        self.assertEqual(rows[1][0].key, 'black-ops-7')


class HotGameCalendarApiTests(APITestCase):
    def test_public_calendar_endpoint(self):
        res = self.client.get(reverse('blog-calendar'))
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data['postsPerWeek'], 2)
        self.assertEqual(len(data['thisWeek']), 2)
        self.assertGreaterEqual(len(data['upcoming']), 2)
        self.assertIn('angle', data['thisWeek'][0])
        self.assertIn('publishable', data['thisWeek'][0])
