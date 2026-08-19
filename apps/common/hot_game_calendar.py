"""Hot-game editorial calendar: 2 original Coremega posts per week.

Not a news crawler. Each slot is a buyer-guide angle + CTA to /game/{id}.
Rotate 9 titles; every game appears twice per 9-week cycle.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

TEHRAN = ZoneInfo('Asia/Tehran')
# First Monday of this roster (Tehran). Week 0 = GTA VI + Battlefield 6.
CALENDAR_START = date(2026, 8, 17)
POSTS_PER_WEEK = 2

# Original buyer angles — not recaps of IGN/Kotaku.
HOT_GAMES: tuple[dict, ...] = (
    {
        'key': 'gta-vi',
        'title': 'Grand Theft Auto VI',
        'title_fa': 'جی‌تی‌ای ۶',
        'game_id': 'ps-gta6',
        'pillar_slug': 'gheymat-account-gta-6',
        'in_catalog': True,
        'angle': (
            'قبل از پیش‌خرید: ادیشن، ظرفیت آنلاین، و اینکه عدد قدیمی را مبنای خرید نکنی.'
        ),
    },
    {
        'key': 'battlefield-6',
        'title': 'Battlefield 6',
        'title_fa': 'بتلفیلد ۶',
        'game_id': 'ps-battlefield-6',
        'pillar_slug': 'gheymat-account-battlefield-6',
        'in_catalog': True,
        'angle': (
            'شوتر آنلاین: ظرفیت ۱ معمولاً کافی نیست؛ ۲ و ۳ را با قیمت کنار هم ببین.'
        ),
    },
    {
        'key': 'black-ops-7',
        'title': 'Call of Duty: Black Ops 7',
        'title_fa': 'کال آو دیوتی بلک اپس ۷',
        'game_id': 'ps-call-of-duty-black-ops-7',
        'pillar_slug': 'gheymat-account-black-ops-7',
        'in_catalog': True,
        'angle': (
            'نسخه را قاطی نکن: Black Ops 7 با Cold War / MW یکی نیست؛ بعد قیمت را مقایسه کن.'
        ),
    },
    {
        'key': 'mortal-kombat-1',
        'title': 'Mortal Kombat 1',
        'title_fa': 'مورتال کامبت ۱',
        'game_id': 'ps-mortal-kombat-1',
        'pillar_slug': 'gheymat-account-mortal-kombat-1',
        'in_catalog': True,
        'angle': (
            'پایه یا Definitive: ادیشن اشتباه گران تمام می‌شود؛ ظرفیت را با آنلاین بودن چک کن.'
        ),
    },
    {
        'key': 'fc-27',
        'title': 'EA Sports FC 27',
        'title_fa': 'فیفا ۲۷ / FC 27',
        'game_id': 'ps-ea-fc-27',
        'pillar_slug': 'gheymat-account-fc-27',
        'in_catalog': True,
        'angle': (
            'فیفا ۲۷ همان FC 27 است؛ Ultimate Team یعنی آنلاین — ظرفیت را قبل از خرید مشخص کن.'
        ),
    },
    {
        'key': 'spiderman-2',
        'title': "Marvel's Spider-Man 2",
        'title_fa': 'اسپایدرمن ۲',
        'game_id': 'ps-spiderman2',
        'pillar_slug': 'kharid-account-spiderman-2',
        'in_catalog': True,
        'angle': (
            'بیشتر استوری آفلاین است؛ ظرفیت ۱ اغلب کافی است، ارزان‌ترین عدد بدون ظرفیت نه.'
        ),
    },
    {
        'key': 're-requiem',
        'title': 'Resident Evil: Requiem',
        'title_fa': 'رزیدنت اویل ریکوییم',
        'game_id': 'ps-resident-evil-requiem',
        'pillar_slug': 'gheymat-account-resident-evil-requiem',
        'in_catalog': True,
        'angle': (
            'کمپین ترسناک معمولاً آفلاین است؛ ادیشن دلوکس را با استاندارد قاطی نکن.'
        ),
    },
    {
        'key': 'forza-horizon-6',
        'title': 'Forza Horizon 6',
        'title_fa': 'فورزا هورایزن ۶',
        'game_id': '',
        'pillar_slug': '',
        'in_catalog': False,
        'angle': (
            'با هورایزن ۵ قاطی نشود. تا صفحهٔ کاتالوگ ساخته شود فقط زاویهٔ خریدار آماده است؛ منتشر نکن.'
        ),
    },
    {
        'key': 'lego-batman-legacy',
        'title': 'LEGO Batman: Legacy of the Dark Knight',
        'title_fa': 'لگو بتمن',
        'game_id': '',
        'pillar_slug': '',
        'in_catalog': False,
        'angle': (
            'کوآپ خانوادگی: ظرفیت را با تعداد بازیکن هماهنگ کن. تا بازی در کاتالوگ نباشد پست ایندکس نشود.'
        ),
    },
)


@dataclass(frozen=True)
class CalendarSlot:
    week_index: int
    week_start: date
    week_end: date
    position: int
    key: str
    title: str
    title_fa: str
    game_id: str
    pillar_slug: str
    in_catalog: bool
    angle: str
    game_path: str
    blog_path: str
    publishable: bool


def _monday_on_or_before(d: date) -> date:
    return d - timedelta(days=d.weekday())


def week_index_for(d: date | None = None) -> int:
    day = d or datetime.now(TEHRAN).date()
    monday = _monday_on_or_before(day)
    start = _monday_on_or_before(CALENDAR_START)
    delta_weeks = (monday - start).days // 7
    n = len(HOT_GAMES)
    return delta_weeks % n


def slots_for_week(week_index: int, *, week_start: date | None = None) -> list[CalendarSlot]:
    n = len(HOT_GAMES)
    idx = week_index % n
    start = week_start or (
        _monday_on_or_before(CALENDAR_START) + timedelta(weeks=week_index)
    )
    end = start + timedelta(days=6)
    out: list[CalendarSlot] = []
    for pos in range(POSTS_PER_WEEK):
        game = HOT_GAMES[(idx * POSTS_PER_WEEK + pos) % n]
        gid = game['game_id']
        slug = game['pillar_slug']
        publishable = bool(game['in_catalog'] and gid and slug)
        out.append(
            CalendarSlot(
                week_index=idx,
                week_start=start,
                week_end=end,
                position=pos + 1,
                key=game['key'],
                title=game['title'],
                title_fa=game['title_fa'],
                game_id=gid,
                pillar_slug=slug,
                in_catalog=bool(game['in_catalog']),
                angle=game['angle'],
                game_path=f'/game/{gid}' if gid else '',
                blog_path=f'/blog/{slug}' if slug else '',
                publishable=publishable,
            )
        )
    return out


def this_week(d: date | None = None) -> list[CalendarSlot]:
    day = d or datetime.now(TEHRAN).date()
    monday = _monday_on_or_before(day)
    return slots_for_week(week_index_for(day), week_start=monday)


def upcoming_weeks(count: int = 5, *, d: date | None = None) -> list[list[CalendarSlot]]:
    day = d or datetime.now(TEHRAN).date()
    monday = _monday_on_or_before(day)
    start_idx = week_index_for(day)
    rows = []
    for i in range(max(1, count)):
        start = monday + timedelta(weeks=i)
        rows.append(slots_for_week(start_idx + i, week_start=start))
    return rows


def slot_to_dict(slot: CalendarSlot) -> dict:
    return {
        'weekIndex': slot.week_index,
        'weekStart': slot.week_start.isoformat(),
        'weekEnd': slot.week_end.isoformat(),
        'position': slot.position,
        'key': slot.key,
        'title': slot.title,
        'titleFa': slot.title_fa,
        'gameId': slot.game_id,
        'pillarSlug': slot.pillar_slug,
        'inCatalog': slot.in_catalog,
        'angle': slot.angle,
        'gamePath': slot.game_path,
        'blogPath': slot.blog_path,
        'publishable': slot.publishable,
    }
