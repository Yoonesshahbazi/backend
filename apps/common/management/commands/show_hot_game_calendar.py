"""Print the hot-game editorial calendar (2 original posts / week)."""

from django.core.management.base import BaseCommand

from apps.common.hot_game_calendar import upcoming_weeks


class Command(BaseCommand):
    help = 'Show this week and upcoming original hot-game blog slots'

    def add_arguments(self, parser):
        parser.add_argument('--weeks', type=int, default=5)

    def handle(self, *args, **options):
        weeks = upcoming_weeks(max(1, options['weeks']))
        for week in weeks:
            if not week:
                continue
            first = week[0]
            self.stdout.write(
                f"\nهفته {first.week_start.isoformat()} تا {first.week_end.isoformat()}"
            )
            for slot in week:
                flag = 'OK' if slot.publishable else 'صبر — هنوز کاتالوگ نیست'
                self.stdout.write(
                    f"  {slot.position}. {slot.title_fa} [{flag}]\n"
                    f"     زاویه: {slot.angle}\n"
                    f"     بازی: {slot.game_path or '—'}  مطلب: {slot.blog_path or '—'}"
                )
