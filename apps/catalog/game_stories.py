"""Curated Persian plot summaries for hot catalog games (Wave 1).

Single source of truth for Game.description on the game-detail «داستان» tab.
Store autofill must not overwrite these IDs (see services_descriptions).
"""
from __future__ import annotations

from dataclasses import dataclass

from apps.catalog.models import Game
from apps.catalog.services_descriptions import is_placeholder_description


@dataclass(frozen=True)
class GameStory:
    game_id: str
    story_fa: str
    pillar_slug: str = ''


# Wave 1 — hot games + SEO pillars (manual editorial).
GAME_STORIES: tuple[GameStory, ...] = (
    GameStory(
        game_id='ps-gta6',
        pillar_slug='gheymat-account-gta-6',
        story_fa=(
            'Grand Theft Auto VI تو را به ایالت خیالی لئونیدا و Vice City می‌برد؛ '
            'جایی که لوسیا و جیسون، زوج جنایتکار، در شبکه‌ای از قدرت، فساد و '
            'سرقت برای بقا می‌جنگند. تو نقش این دو را در یک جهان باز زنده '
            'بازی می‌کنی — نه فقط تیراندازی، بلکه رابطه، فرار و تصمیم‌های '
            'هم‌زمان. کمپین داستانی اصلی است؛ بخش آنلاین جداست و برای خرید '
            'اکانت باید ببینی کدام بخش را می‌خواهی.'
        ),
    ),
    GameStory(
        game_id='ps-battlefield-6',
        pillar_slug='gheymat-account-battlefield-6',
        story_fa=(
            'Battlefield 6 سال ۲۰۲۷ را روایت می‌کند؛ وقتی ناتو در حال فروپاشی '
            'است و شرکت نظامی خصوصی Pax Armata در خلأ قدرت رشد کرده. تو عضو '
            'یگان Marine Raiders با نام Dagger 1-3 هستی — از ساحل جبل‌الطارق '
            'تا کوچه‌های شهری و بیابان. کمپین یک جنگ فیلم‌وار است؛ مولتی‌پلیر '
            'همان جنگ بدون تیتراژ. اگر برای اسکاد آنلاین می‌خری، ظرفیت آنلاین '
            'مهم‌تر از blurb استور است.'
        ),
    ),
    GameStory(
        game_id='ps-call-of-duty-black-ops-7',
        pillar_slug='gheymat-account-black-ops-7',
        story_fa=(
            'Call of Duty: Black Ops 7 یک کمپین نظامی تیره دارد، ولی قلب '
            'تجربه برای بیشتر بازیکنان مولتی‌پلیر، رنک و فصل‌های آنلاین است. '
            'تو در نقش اپراتورهای Black Ops وارد عملیات‌های مخفی، نقشه‌های '
            'رقابتی و حالت‌های زامبی می‌شوی — هر فصل محتوای تازه می‌آورد. '
            'Cold War یا MW3 با این عنوان یکی نیست؛ قبل از خرید اسم کامل '
            'Black Ops 7 را در آفر چک کن. برای رنکد، اکانت آنلاین لازم است.'
        ),
    ),
    GameStory(
        game_id='ps-mortal-kombat-1',
        pillar_slug='gheymat-account-mortal-kombat-1',
        story_fa=(
            'Mortal Kombat 1 خط زمانی تازه‌ای می‌سازد: لیو کنگ پس از تبدیل '
            'شدن به خدای آتش، دنیایی جدید برای حفظ تعادل قلمروها می‌سازد. '
            'جنگجویان افسانه‌ای با سرنوشت‌ها و روابطی متفاوت دوباره دور هم '
            'جمع می‌شوند و تورنمنت مرگبار مورتال کامبت از نو آغاز می‌شود. '
            'تاور Kombat و کمپین سینمایی برای Alone است؛ رنکد و آنلاین بخش '
            'جداست. Definitive Edition محتوای بیشتری دارد — ادیشن را با آفر '
            'فروشگاه یکی کن.'
        ),
    ),
    GameStory(
        game_id='ps-ea-fc-27',
        pillar_slug='gheymat-account-fc-27',
        story_fa=(
            'EA Sports FC 27 «داستان» سنتی ندارد؛ تو مدیر، مربی یا بازیکن '
            'خودت را در فصل فوتبال ۲۰۲۶–۲۷ می‌سازی. Career و Ultimate Team '
            'قلب بازی‌اند: یکی مسیر تک‌نفرهٔ باشگاه، دیگری ساخت تیم آنلاین '
            'و رقابت فصلی. فیفا ۲۷ و FC 27 یکی هستند. اگر Ultimate Team '
            'می‌خواهی، اکانت باید برای آنلاین مناسب باشد — ظرفیت ۱ فقط '
            'آفلاین است.'
        ),
    ),
    GameStory(
        game_id='ps-spiderman2',
        pillar_slug='kharid-account-spiderman-2',
        story_fa=(
            'Marvel’s Spider-Man 2 در نیویورک جریان دارد؛ پیتر پارکر و '
            'مایلز مورالز هم‌زمان از شهر در برابر Venom و بازگشت Kraven '
            'محافظت می‌کنند. تو هر دو Spider-Man را بازی می‌کنی — سبک '
            'مبارزه، نوسان و داستان برای هر کدام فرق دارد. کمپین اصلی '
            'آفلاین است و برای تجربهٔ داستانی ظرفیت ۱ اغلب کافی است؛ '
            'محتوای آنلاین یا DLC جداست.'
        ),
    ),
    GameStory(
        game_id='ps-resident-evil-requiem',
        pillar_slug='gheymat-account-resident-evil-requiem',
        story_fa=(
            'Resident Evil Requiem یک تجربهٔ survival horror تک‌نفره است؛ '
            'ترس، کمبود منابع و کشف راز یک بحران بیولوژیک در مرکز آن. '
            'تو در نقش شخصیت‌های اصلی وارد محیط‌های تنگ و خطرناک می‌شوی — '
            'هر گلوله و هر درمان ارزش دارد. پایان و پیچش‌ها را اینجا '
            'لو نمی‌دهیم. برای کمپین وحشت، ظرفیت ۱ معمولاً کافی است؛ '
            'Requiem را با Village یا Remake قاطی نکن.'
        ),
    ),
    GameStory(
        game_id='ps-ac-shadows',
        pillar_slug='gheymat-account-ac-shadows',
        story_fa=(
            'Assassin’s Creed Shadows در ژاپن فئودال اواخر قرن شانزدهم '
            'و دوران سنگوکو جریان دارد. نائوه، شینوبی ایگا، و یاسوکه، '
            'سامورایی افسانه‌ای، ابتدا در دو جبهه‌اند و کم‌کم هم‌پیمان '
            'می‌شوند تا علیه توطئهٔ تمپلارها و سازمان شین‌باکوفو بجنگند '
            'و برادری اساسین‌های ژاپن را بازسازی کنند. کمپین و جهان‌باز '
            'برای Alone است؛ آنلاین اختیاری است.'
        ),
    ),
    GameStory(
        game_id='ps-ghost-of-yotei',
        pillar_slug='gheymat-account-ghost-of-yotei',
        story_fa=(
            'Ghost of Yōtei تو را به شمال ژاپن و منطقهٔ Yotei در دورهٔ '
            'Edo می‌برد — ادامهٔ روح Ghost of Tsushima، ولی با قهرمان '
            'تازه و فضای برفی و کوهستانی. تو یک ronin مرموز را دنبال '
            'می‌کنی که برای انتقام و عدالت در سرزمینی پر از باندیت و '
            'فشار سامورایی‌ها می‌جنگد. کمپین و گشت‌وگذار آفلاین است؛ '
            'Legends و کوآپ آنلاین بخش جداست.'
        ),
    ),
    GameStory(
        game_id='ps-the-blood-of-dawnwalker',
        pillar_slug='barrasi-the-blood-of-dawnwalker',
        story_fa=(
            'The Blood of Dawnwalker تو را به اروپای قرن چهاردهم می‌برد. '
            'نقش Coen را می‌گیری: روز انسان، شب خون‌آشام. خانواده در خطر است '
            'و ساعت بازی حدود سی روز جلو می‌رود؛ هر مأموریت زمان می‌برد. '
            'استودیو Rebel Wolves از کهنه‌کارهای Witcher 3 است و Bandai Namco '
            'منتشرش کرده. پایان و پیچش‌ها را اینجا لو نمی‌دهیم. کمپین داستانی '
            'است؛ قبل از خرید، قیمت اکانت قانونی را همان روز در جدول ببین.'
        ),
    ),
)

_STORY_BY_ID: dict[str, GameStory] = {s.game_id: s for s in GAME_STORIES}
CURATED_GAME_STORY_IDS: frozenset[str] = frozenset(_STORY_BY_ID.keys())


def is_curated_game_story(game_id: str) -> bool:
    return game_id in CURATED_GAME_STORY_IDS


def story_pillar_slug(game_id: str) -> str:
    row = _STORY_BY_ID.get(game_id)
    return row.pillar_slug if row else ''


def get_game_story(game_id: str) -> GameStory | None:
    return _STORY_BY_ID.get(game_id)


def _should_update(game: Game, story: GameStory, *, force: bool) -> bool:
    if force:
        return True
    current = (game.description or '').strip()
    if not current or is_placeholder_description(current):
        return True
    # Already has this curated text — skip noisy writes.
    return current.strip() != story.story_fa.strip()


def ensure_game_stories(
    *,
    game_id: str = '',
    force: bool = False,
    log=None,
) -> dict[str, int]:
    """Upsert curated story_fa into Game.description for Wave-1 hot games."""
    emit = log or (lambda msg: None)
    updated = 0
    skipped = 0
    missing = 0

    stories = GAME_STORIES
    if game_id:
        row = _STORY_BY_ID.get(game_id)
        stories = (row,) if row else ()

    for story in stories:
        game = Game.objects.filter(pk=story.game_id).first()
        if not game:
            missing += 1
            emit(f'missing game: {story.game_id}')
            continue
        if not _should_update(game, story, force=force):
            skipped += 1
            continue
        game.description = story.story_fa.strip()
        game.save(update_fields=['description', 'updated_at'])
        updated += 1
        emit(f'updated {story.game_id} ({len(story.story_fa)} chars)')

    return {
        'total': len(GAME_STORIES),
        'updated': updated,
        'skipped': skipped,
        'missing': missing,
    }
