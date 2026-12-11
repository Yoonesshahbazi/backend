"""Original SEO pillar posts (not crawled). Upserted by management command / crawl tick."""

from __future__ import annotations

from datetime import timedelta

from django.utils import timezone

from apps.common.models import BlogPost

ORIGINAL_SOURCE_PREFIX = 'https://coremega.ir/original/'

# Coremega-personalized Persian slug (not a shop product URL).
GTA6_SLEEP_WEIGHT_SLUG = 'خبر-gta-6-جی-تی-ای-6-خواب-وزن'
GTA6_WEAPONS_NPC_SLUG = 'خبر-gta-6-اسلحه-npc'
GTA6_UNLOCK_TIMES_SLUG = 'خبر-gta6-ساعت-باز-شدن-gta-6-دور-دنیا-یکی-نیست'
GTA6_HEAT_SLUG = 'خبر-gta-6-heat-پلیس'
GTA6_MIAMI_SIGN_SLUG = 'خبر-gta-6-تابلو-vice-city-میامی'
GTA6_ALBUM_SLUG = 'خبر-gta-6-آلبوم-the-album'
GTA6_POSTER_SLUG = 'خبر-gta-6-پوستر-فروشگاه'
GTA6_PRELOAD_PRICE_SLUG = 'خبر-gta-6-پیش-لود-قیمت-کد-داخل-جعبه'
GTA6_PC_STREAM_SLUG = 'خبر-gta-6-pc-استریم-انحصاری-نیست'
GTA6_LOVE_MAGAZINE_SLUG = 'خبر-gta-6-مصاحبه-love-جیسون-لوسیا'
GTA6_LAUNCH_TRAILER_SLUG = 'خبر-gta-6-تریلر-لانچ'
GTA6_TV_AD_SLUG = 'خبر-gta-6-تبلیغ-تلویزیون'
GTA6_EDGE_PREVIEW_SLUG = 'خبر-gta-6-جزئیات-edge-بنزین-پلیس'
GTA6_CODE_INBOX_SLUG = 'خبر-gta-6-جعبه-کد-دانلود'
GTA6_PRELOAD_LIVE_SLUG = 'خبر-gta-6-پیش-لود-شروع-شد'
GTA6_PRELOAD_TRAILER_SLUG = 'خبر-gta-6-تریلر-پیش-لود'
GTA6_PRESALES_SLUG = 'خبر-gta-6-برآورد-پیش-فروش'
GTA6_LEONIDA_MAP_SLUG = 'خبر-gta-6-پوستر-نقشه-leonida'
GTA6_KOREA_RATING_SLUG = 'خبر-gta-6-کره-جنوبی-ممنوع-نشد'
GTA6_PTO_SURVEY_SLUG = 'خبر-gta-6-نظرسنجی-مرخصی'
GTA6_KURTAJ_PLEA_SLUG = 'خبر-gta-6-اقرار-هکر-لیک-لندن'
GTA6_METASCORE_SLUG = 'خبر-gta-6-امتیاز-99-متاکریتیک'
GTA6_WEEKEND_SALES_SLUG = 'خبر-gta-6-برآورد-فروش-آخر-هفته'
GTA6_PS_LAUNCH_SLUG = 'خبر-gta-6-بزرگ-ترین-لانچ-پلی-استیشن'
GTA6_PATCH_SLUG = 'خبر-gta-6-آپدیت-اول-کرش-wanted'
GTA6_XBOX_LEAK_SLUG = 'خبر-gta-6-بیلد-ایکس-باکس-روی-pc-بازی-نمی-شود'
GTA6_WEEK1_SALES_SLUG = 'خبر-gta-6-فروش-53-میلیون-هفته-اول'
GTA6_PC_FAKE_60FPS_SLUG = 'خبر-gta-6-پورت-جعلی-pc-بدافزار-60-فریم'
GTA6_USER_SCORE_SLUG = 'خبر-gta-6-امتیاز-کاربران-متاکریتیک-5-6'
GTA6_PATCH3_SLUG = 'خبر-gta-6-آپدیت-سوم-ماموریت'
GTA6_ONLINE_2027_SLUG = 'خبر-gta-6-آنلاین-تابستان-2027'
GTA6_IRAQ_BAN_SLUG = 'خبر-gta-6-ممنوعیت-عراق'
FC27_EARLY_ACCESS_SLUG = 'خبر-fc-27-ارلی-اکسس-امتیاز'
FC27_LITE_SLUG = 'خبر-fc-27-lite-رایگان'
FC27_REVIEWS_SLUG = 'خبر-fc-27-امتیاز-متاکریتیک-نقد'
FC27_UPDATE_SLUG = 'خبر-fc-27-آپدیت-v1-0-4-فصل-دوم'
FC27_GROUNDS_RESET_SLUG = 'خبر-fc-27-ریست-امتیاز-grounds'
FC27_BALANCE_UPDATE_SLUG = 'خبر-fc-27-آپدیت-بالانس-v1-2'
MW4_LAUNCH_SLUG = 'خبر-modern-warfare-4-لانچ'
MW4_POSSESSION_UPDATE_SLUG = 'خبر-modern-warfare-4-آپدیت-possession'
MW4_ITAEWON_SLUG = 'خبر-modern-warfare-4-حذف-تصاویر-itaewon'
DUNE_SOLO_SLUG = 'خبر-dune-awakening-تک-نفره'
DAWNWALKER_MILLION_SLUG = (
    'خبر-the-blood-of-dawnwalker-dawnwalker-یک-میلیون-فروخت-استودیو-نویسنده-میخواد'
)
BF6_RAPID_ROYALE_SLUG = 'خبر-مود-تازه-battlefield-6-شبیه-بتلرویال-سریع-وارزون-است'
AION2_LAUNCH_SLUG = 'خبر-aion-2-رایگان-استیم'

# Merged into gheymat-account-gta-6; keep URL redirects on the front, unpublish here.
SEO_UNPUBLISH_SLUGS: tuple[str, ...] = (
    'kharid-account-gta-6',
    'gta-6-zarfiat-account',
    'gta-6-zaman-enteshar',
    'khabar-gta-6-cyberleek-lik-rakstar',
    'gta-6-netflix-extended-look-27-mordad',
)

# Old public slugs → new slugs. Front keeps 301s in vercel.json.
SEO_SLUG_RENAMES: tuple[tuple[str, str], ...] = (
    ('khabar-gta-6-cyberleek-lik-rakstar', 'khabar-gta-6-cyberleek-lik-rockstar'),
    ('gta-6-60b32619', 'khabar-gta-6-lucia-katesin'),
    ('gta-6-d327e1b8', 'khabar-gta-6-taaviz-lucia-jason'),
    ('gta-6-8ad08b98', 'khabar-gta-6-netflix-saat-iran'),
    ('gta-6-eb6d75c5', 'khabar-gta-6-faaliat-janebi'),
    ('gta-6-7e8a7ed8', GTA6_SLEEP_WEIGHT_SLUG),
    ('dune-awakening-mmo-3e0ee18a', DUNE_SOLO_SLUG),
    ('blood-of-dawnwalker-b22709b3', 'khabar-dawnwalker-boss-dadgah'),
    ('post-54387ff1', 'khabar-dawnwalker-infamy-ahkam'),
)

DAWNWALKER_GAME_ID = 'ps-the-blood-of-dawnwalker'
DAWNWALKER_REVIEW_SLUG = 'barrasi-the-blood-of-dawnwalker'
DAWNWALKER_BOSS_SLUG = 'khabar-dawnwalker-boss-dadgah'
DAWNWALKER_INFAMY_SLUG = 'khabar-dawnwalker-infamy-ahkam'

# Campaign hub article — published for direct/banner links, hidden from /blog guides grid.
SEO_CAMPAIGN_SLUGS: frozenset[str] = frozenset({'gheymat-account-gta-6'})

# Hot-money SEO order (matches product priority; used by front guide tiles too).
SEO_GUIDE_PRIORITY_SLUGS: tuple[str, ...] = (
    'khabar-gta-6-gameplay-netflix',
    'khabar-gta-6-netflix-pasfarda',
    'gheymat-account-fc-27',
    'gheymat-account-black-ops-7',
    'gheymat-account-battlefield-6',
    'gheymat-account-ghost-of-yotei',
    'gheymat-account-resident-evil-requiem',
    'gheymat-account-ac-shadows',
    'gheymat-account-mortal-kombat-1',
    'checklist-kharid-account-ghanooni',
)


def _esc(text: str) -> str:
    return (
        (text or '')
        .replace('&', '&amp;')
        .replace('<', '&lt;')
        .replace('>', '&gt;')
        .replace('"', '&quot;')
    )


def _faq_html(items: list[tuple[str, str]]) -> str:
    """Minimal collapsible FAQ block (styled on the front as .blog-faq)."""
    chunks = [
        '<section class="blog-faq" aria-label="سوالات پرتکرار">',
        '<h2>سوالات پرتکرار</h2>',
    ]
    for q, a in items:
        chunks.append(
            '<details class="blog-faq-item">'
            f'<summary>{_esc(q)}</summary>'
            f'<div class="blog-faq-a"><p>{_esc(a)}</p></div>'
            '</details>'
        )
    chunks.append('</section>')
    return '\n'.join(chunks)


def _cta(game_id: str, label: str) -> str:
    return (
        f'<p class="blog-cta">'
        f'<a class="blog-cta-link" href="/game/{_esc(game_id)}">{_esc(label)}</a>'
        f'</p>'
    )


def _story_frame(*, src: str, alt: str, caption: str) -> str:
    return (
        '<figure class="blog-story-frame">'
        f'<img src="{_esc(src)}" alt="{_esc(alt)}" width="960" height="540" loading="lazy" />'
        f'<figcaption>{_esc(caption)}</figcaption>'
        '</figure>'
    )


def _side_shot(name: str, alt: str, caption: str) -> str:
    return _story_frame(
        src=f'/blog-media/gta6-side-{name}.webp',
        alt=alt,
        caption=caption,
    )


def _dawn_shot(name: str, alt: str, caption: str) -> str:
    return _story_frame(
        src=f'/blog-media/dawnwalker-{name}.webp',
        alt=alt,
        caption=caption,
    )


def _dawnwalker_hub_links() -> str:
    """Price table is the cluster head; blogs point back to it like GTA 6 → /game/ps-gta6."""
    return (
        '<ul>'
        f'<li><a href="/game/{DAWNWALKER_GAME_ID}">'
        'جدول قیمت اکانت قانونی The Blood of Dawnwalker</a></li>'
        f'<li><a href="/blog/{DAWNWALKER_REVIEW_SLUG}">'
        'نقد گیمرانه Dawnwalker؛ روز انسان، شب خون</a></li>'
        f'<li><a href="/blog/{DAWNWALKER_BOSS_SLUG}">باس‌های دادگاه Dawnwalker</a></li>'
        f'<li><a href="/blog/{DAWNWALKER_INFAMY_SLUG}">احکام Infamy دادگاه</a></li>'
        f'<li><a href="/blog/{DAWNWALKER_MILLION_SLUG}">Dawnwalker زد یک میلیون</a></li>'
        '</ul>'
    )


def _story_split(left_title: str, left_body: str, right_title: str, right_body: str) -> str:
    return (
        '<div class="blog-story-split">'
        '<article class="blog-story-card">'
        f'<h3>{_esc(left_title)}</h3><p>{_esc(left_body)}</p>'
        '</article>'
        '<article class="blog-story-card is-pick">'
        f'<h3>{_esc(right_title)}</h3><p>{_esc(right_body)}</p>'
        '</article>'
        '</div>'
    )


def _story_beats(items: list[tuple[str, str, str]]) -> str:
    """Dossier-style beats: (label, title, body). Spoiler-safe world setup."""
    cards = []
    for label, title, body in items:
        cards.append(
            '<article class="blog-story-beat">'
            f'<p class="blog-story-beat-label">{_esc(label)}</p>'
            f'<h3>{_esc(title)}</h3>'
            f'<p>{_esc(body)}</p>'
            '</article>'
        )
    return f'<div class="blog-story-beats">{"".join(cards)}</div>'


# Transactional keywords around legal-account intent + hot games + guide links.
SEO_PILLAR_POSTS: list[dict] = [
    {
        'slug': 'gheymat-account-gta-6',
        'title': 'GTA 6 legal account campaign guide',
        'title_fa': 'GTA 6؛ از تاریخ انتشار تا قیمت اکانت قانونی',
        'excerpt_fa': (
            'GTA 6 روز ۱۹ نوامبر ۲۰۲۶ منتشر می‌شه. اینجا آخرین خبرهای رسمی، '
            'نسخه‌ها، ظرفیت و نکاتی که قبل از خرید اکانت قانونی باید بدونی رو می‌خونی.'
        ),
        'cover_image': 'https://coremega.ir/banners/gta-6.webp',
        'game_ids': ['ps-gta6'],
        'list_on_blog': False,
        'body_fa': """
<p class="blog-lead">اگه می‌خوای <strong>GTA 6</strong> را در ایران قانونی بخری، اول ادیشن و ظرفیت را مشخص کن، بعد <a href="/game/ps-gta6">قیمت اکانت جی تی ای ۶</a> را همان روز در جدول فروشگاه‌ها مقایسه کن. خبر را همین‌جا می‌خونی؛ خرید را در فروشگاه تمام می‌کنی.</p>
<p class="blog-story-punch"><strong>مسیر خرید قانونی جی‌تی‌ای ۶ در ایران: ادیشن درست، ظرفیت درست، جدول قیمت، پرداخت در فروشگاه واقعی.</strong></p>

<h2>فعلاً چه چیزهایی قطعی شده؟</h2>
<ul>
<li><strong>تاریخ انتشار:</strong> ۱۹ نوامبر ۲۰۲۶؛ یعنی حدود ۲۸ آبان ۱۴۰۵.</li>
<li><strong>کنسول‌ها:</strong> پلی‌استیشن ۵ و Xbox Series X|S. نسخه PC همزمان نمی‌آید و تاریخش هنوز اعلام نشده.</li>
<li><strong>ادیشن:</strong> استاندارد ۷۹.۹۹ دلار، Ultimate Edition ۹۹.۹۹ دلار؛ ارتقا حدود ۲۰ دلار.</li>
<li><strong>شخصیت‌های اصلی:</strong> لوسیا و جیسون.</li>
<li><strong>نقشه:</strong> ایالت لئونیدا و نسخه‌ای بزرگ‌تر و زنده‌تر از Vice City.</li>
</ul>
<p>راک‌استار این تاریخ رو در <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a> نوشته و Take-Two هم در گزارش‌های ۲۰۲۶ دوباره تأییدش کرده. پس فعلاً ۱۹ نوامبر معتبرترین تاریخی‌ـه که داریم.</p>

<h2>از تریلرها چی فهمیدیم؟</h2>
<p>این بار قصه حول لوسیا و جیسون می‌چرخه؛ دو نفری که بعد از خراب‌شدن یک سرقت، وسط یک ماجرای جنایی بزرگ گیر می‌افتن. فضای آفتابی Vice City هنوز سر جاشه، ولی پشت این ظاهر رنگی با دنیایی پر از جرم، شبکه‌های اجتماعی و آدم‌های عجیب طرفیم.</p>
<p>تریلر دوم بخش بیشتری از رابطهٔ لوسیا و جیسون، شهرها، ساحل‌ها و حیات‌وحش لئونیدا رو نشون داد. هنوز گیم‌پلی کامل و بدون تدوین ندیدیم؛ بنابراین ویدیوهایی که با عنوان «گیم‌پلی نهایی» می‌چرخن، لزوماً رسمی نیستن.</p>

<h2>نسخه استاندارد یا آلتیمیت؟</h2>
<p>موقع خرید فقط اسم GTA 6 رو نبین. راکستار دو نسخه اعلام کرده:</p>
<ul>
<li><strong>استاندارد ۷۹.۹۹ دلار:</strong> داستان اصلی. نسخه فیزیکی هم کد دانلود است، نه دیسک کامل بازی.</li>
<li><strong>Ultimate Edition ۹۹.۹۹ دلار:</strong> همان بازی + خودرو، سلاح، لباس و مأموریت انحصاری.</li>
</ul>
<p>اگر اول استاندارد بگیری، بعداً هم می‌تونی با حدود <strong>۲۰ دلار</strong> به آلتیمیت ارتقا بدی. تا <strong>۲۰ نوامبر ۲۰۲۶</strong> (۲۹ آبان ۱۴۰۵) خرید یا پیش‌خرید هر دو نسخه، بسته <strong>Vintage Vice City Pack</strong> را هم می‌دهد.</p>
<p>این عددها دلار رسمی‌ان، نه قیمت تومان فروشگاه‌های ایران. قبل از پرداخت، اسم ادیشن داخل آفر فروشگاه رو با نسخه‌ای که واقعاً می‌خوای چک کن. نقطهٔ شروع قیمت: <a href="/game/ps-gta6">جدول اکانت قانونی جی‌تی‌ای ۶</a>؛ جزئیات انتشار: <a href="/landing/gta6">راهنمای جی‌تی‌ای ۶</a>.</p>

<h2>قیمت اکانت قانونی GTA 6 چقدره؟</h2>
<p>هنوز برای گفتن یک قیمت ثابت زوده. قیمت نهایی به ادیشن، ظرفیت و فروشگاهی که ازش می‌خری بستگی داره و نزدیک انتشار مدام تغییر می‌کنه. برای همین بهتره به‌جای اعتماد به یک عدد قدیمی، <a href="/game/ps-gta6">قیمت GTA 6 بین فروشگاه‌ها</a> رو همون روز مقایسه کنی.</p>
<p>Coremega خودش اکانت نمی‌فروشه؛ قیمت و موجودی فروشگاه‌ها رو کنار هم می‌ذاره تا لازم نباشه چند سایت رو جداگانه بگردی.</p>
<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-gta6">مقایسه قیمت اکانت GTA 6</a></p>

<h2>کدوم ظرفیت به درد تو می‌خوره؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> فقط آفلاین؛ مناسب کسی که بیشتر برای داستان بازی می‌آد.</li>
<li><strong>ظرفیت ۲:</strong> آنلاین و آفلاین؛ انتخاب کامل‌تر برای کسی که هم استوری می‌خواد هم GTA Online بعدی.</li>
<li><strong>ظرفیت ۳:</strong> فقط آنلاین؛ معمولاً اقتصادی‌تره، ولی بدون اینترنت انتخاب مطمئنی نیست.</li>
</ul>
<p>اگه هنوز بین این سه مورد شک داری، <a href="/guides/ps-account-capacities">راهنمای کامل ظرفیت‌ها</a> رو بخون. تعریف شفاف خرید هم اینجاست: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>اشتباهات رایج قبل از خرید</h2>
<ul>
<li>خرید با عجله فقط به‌خاطر «ارزون‌ترین عدد» بدون چک ادیشن و ظرفیت</li>
<li>اعتماد به اسکرین‌شات قیمت قدیمی نزدیک لانچ</li>
<li>خرید از فروشندهٔ مبهم به‌جای فروشگاه واقعی با صفحهٔ محصول مشخص</li>
<li>نادیده گرفتن این‌که GTA Online و آپدیت‌ها معمولاً به آنلاین پایدار نیاز دارن</li>
</ul>

<h2>قبل از خرید این چند مورد رو چک کن</h2>
<ol>
<li>اسم ادیشن دقیقاً همونی باشه که می‌خوای.</li>
<li>ظرفیت داخل عنوان و توضیحات آفر مشخص باشه.</li>
<li>موجودی و شرایط فعال‌سازی فروشگاه رو بخون.</li>
<li>قیمت چند فروشگاه رو با هم ببین؛ ارزون‌ترین گزینه همیشه بهترین انتخاب نیست.</li>
<li>اگه توضیحات آفر مبهمه، قبل از پرداخت از فروشگاه سؤال کن.</li>
</ol>

<h2>تا انتشار چه خبرهایی رو دنبال کنیم؟</h2>
<p>نگاه تمدیدشده رسمی ۲۷ اوت روی نت‌فلیکس پخش شد. <a href="/blog/khabar-gta-6-gameplay-netflix">نقد و بررسی جی‌تی‌ای ۶</a> و <a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی همان فوتیج</a> را بخوان. ساعت پخش: <a href="/blog/khabar-gta-6-netflix-pasfarda">خبر نت‌فلیکس</a> و <a href="/blog/khabar-gta-6-netflix-saat-iran">ساعت ایران برای یوتیوب</a>. هاب خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>
<p>۱۹ آذر: <a href="/blog/خبر-gta-6-ممنوعیت-عراق">عراق فروش GTA 6 را ممنوع کرد</a> و <a href="/blog/خبر-gta-6-آنلاین-تابستان-2027">گزارش آنلاین تا تابستان ۲۰۲۷</a>. ۱۷ آذر: <a href="/blog/خبر-gta-6-آپدیت-سوم-ماموریت">آپدیت سوم سه مأموریت گیرکرده را باز کرد</a>.</p>
<p>۶ آذر: <a href="/blog/خبر-gta-6-امتیاز-کاربران-متاکریتیک-5-6">امتیاز کاربران در متاکریتیک ۵٫۶ شد</a>، <a href="/blog/خبر-gta-6-پورت-جعلی-pc-بدافزار-60-فریم">پورت جعلی PC بدافزار بود و ۶۰ فریم واقعی نیست</a>، و <a href="/blog/خبر-gta-6-فروش-53-میلیون-هفته-اول">برآورد فروش هفتهٔ اول به ۵۳ میلیون نسخه رسید</a>.</p>
<p>۳ آذر: <a href="/blog/خبر-gta-6-بیلد-ایکس-باکس-روی-pc-بازی-نمی-شود">بیلد لیک‌شده GTA 6 روی PC هنوز بازی نمی‌شود</a>.</p>
<p>۲ آذر: <a href="/blog/خبر-gta-6-برآورد-فروش-آخر-هفته">برآورد آخر هفته به ۴۴٫۹ میلیون نسخه رسید</a>، <a href="/blog/خبر-gta-6-بزرگ-ترین-لانچ-پلی-استیشن">بزرگ‌ترین لانچ تاریخ PlayStation</a>، و <a href="/blog/خبر-gta-6-آپدیت-اول-کرش-wanted">آپدیت اول کرش و Wanted</a>.</p>
<p>۲۸ آبان: <a href="/blog/خبر-gta-6-امتیاز-99-متاکریتیک">GTA 6 با امتیاز ۹۹ صدر جدول متاکریتیک شد</a>.</p>
<p>۲۶ آبان: <a href="/blog/خبر-gta-6-اقرار-هکر-لیک-لندن">هکر لیک ۲۰۲۲ GTA 6 در دادگاه لندن اقرار کرد</a>.</p>
<p>۲۳ آبان: <a href="/blog/خبر-gta-6-نظرسنجی-مرخصی">۱۲٫۵ میلیون گیمر برای GTA 6 مرخصی می‌خواهند</a>.</p>
<p>۲۲ آبان: <a href="/blog/خبر-gta-6-کره-جنوبی-ممنوع-نشد">GTA 6 در کره جنوبی ممنوع نشد</a>، <a href="/blog/خبر-gta-6-پوستر-نقشه-leonida">پوستر نقشه Leonida</a>، و <a href="/blog/خبر-gta-6-برآورد-پیش-فروش">برآورد پیش‌فروش تأیید نشد</a>.</p>
<p>۱۰ نوامبر: <a href="/blog/خبر-gta-6-پیش-لود-شروع-شد">پیش‌لود باز شد</a>، <a href="/blog/خبر-gta-6-جعبه-کد-دانلود">جعبه فقط کد دانلود</a>، و <a href="/blog/خبر-gta-6-تریلر-پیش-لود">تریلر Pre-Load Now</a>. تبلیغ تلویزیون از ۲۰ اکتبر: <a href="/blog/خبر-gta-6-تبلیغ-تلویزیون">دو کات از تریلر لانچ</a>. تریلر لانچ ۱۵ اکتبر: <a href="/blog/خبر-gta-6-تریلر-لانچ">مو بلند Jason و پابند Lucia</a>. لیک سایبرلیک این رویداد را کنسل نکرد و تاریخ ۱۹ نوامبر سر جایش است. گزارش کامل لیک: <a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">سایبرلیک و تعقیب راکستار</a>. خبر همه‌گیر دیگر: <a href="/blog/khabar-gta-6-merkhasi-artesh-amerika">مرخصی جی‌تی‌ای ۶ برای سربازان ارتش آمریکا</a>. خواب و وزن لوسیا و جیسون: <a href="/blog/خبر-gta-6-جی-تی-ای-6-خواب-وزن">اپ سلامت داخل بازی</a>. اسلحه و واکنش مردم: <a href="/blog/خبر-gta-6-اسلحه-npc">شاتگان از هوا درنمیاد</a>. ساعت لانچ: <a href="/blog/خبر-gta6-ساعت-باز-شدن-gta-6-دور-دنیا-یکی-نیست">ریجن اکانت، نه نیمه‌شب جهانی</a>. Heat بعد از فرار: <a href="/blog/خبر-gta-6-heat-پلیس">پلیس ولت نمی‌کنه</a>. تابلوی میامی: <a href="/blog/خبر-gta-6-تابلو-vice-city-میامی">سقف سالن Heat</a>. لیست آهنگ: <a href="/blog/خبر-gta-6-آلبوم-the-album">شب Vice City</a>. پوستر فروشگاه: <a href="/blog/خبر-gta-6-پوستر-فروشگاه">دیوار Smyths</a>. این مطلب با خبر رسمی به‌روز می‌شه؛ نه با هر شایعه. نزدیک عرضه دوباره <a href="/game/ps-gta6">جدول قیمت</a> رو چک کن.</p>

<h2>خلاصهٔ ماجرا</h2>
<p>GTA 6 در <strong>۱۹ نوامبر ۲۰۲۶</strong> برای PS5 و Xbox Series X|S می‌آد. برای خرید عجله نکن؛ اول ادیشن و ظرفیت مناسب خودت رو انتخاب کن، بعد <a href="/game/ps-gta6">قیمت فروشگاه‌ها رو کنار هم ببین</a>.</p>

<figure class="blog-inline-art">
  <picture>
    <source type="image/webp" srcset="/blog-media/gta6-collage.webp" />
    <img src="/blog-media/gta6-collage.jpg" width="1024" height="576" alt="آرتورک Grand Theft Auto VI" loading="lazy" />
  </picture>
</figure>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item">
<summary>قیمت قطعی اکانت GTA 6 الان چقدره؟</summary>
<div class="blog-faq-a"><p>هنوز زوده یک عدد ثابت بگی. به ادیشن، ظرفیت و فروشگاه بستگی داره؛ همان روز خرید از صفحهٔ مقایسه قیمت ببین.</p></div>
</details>
<details class="blog-faq-item">
<summary>برای استوری Alone ظرفیت ۱ کافیه؟</summary>
<div class="blog-faq-a"><p>اگه فقط کمپین آفلاین می‌خوای، ظرفیت ۱ منطقیه. اگه Online یا انعطاف آنلاین/آفلاین می‌خوای، معمولاً ۲ یا ۳ بهتره.</p></div>
</details>
<details class="blog-faq-item">
<summary>Coremega خودش GTA 6 می‌فروشه؟</summary>
<div class="blog-faq-a"><p>نه. فقط قیمت و موجودی فروشگاه‌های واقعی را کنار هم می‌ذاریم؛ خرید در سایت همان فروشگاه انجام می‌شه.</p></div>
</details>
<details class="blog-faq-item">
<summary>استاندارد و Ultimate چه فرقی دارن؟</summary>
<div class="blog-faq-a"><p>استاندارد ۷۹.۹۹ دلار داستان اصلی است؛ Ultimate با ۹۹.۹۹ دلار محتوای اضافه دارد. حدود ۲۰ دلار می‌شود ارتقا داد. اسم ادیشن داخل آفر را با نسخه‌ای که می‌خوای مطابقت بده.</p></div>
</details>
<details class="blog-faq-item">
<summary>نسخه PC کی می‌آید؟</summary>
<div class="blog-faq-a"><p>روی لانچ کنسول‌ها نمی‌آید. Rockstar هنوز تاریخ PC اعلام نکرده؛ شایعه را مبنای خرید نگذار.</p></div>
</details>
</section>
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-merkhasi-artesh-amerika',
        'title': 'US Army GTA 6 re-enlistment leave news',
        'title_fa': 'مرخصی جی‌تی‌ای ۶ برای سربازان ارتش آمریکا — خبری که همه‌گیر شد',
        'excerpt_fa': (
            'یک یگان مهندسی در فورت استوارت جورجیا برای سربازانی که دوباره '
            'امضا کنند، چهار روز مرخصی هم‌زمان با جی‌تی‌ای ۶ پیشنهاد داده. '
            'جزئیات، محدودیت‌ها و واکنش شبکه‌های اجتماعی را اینجا بخوانید.'
        ),
        'cover_image': 'https://coremega.ir/blog-media/gta6-army-esports.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="خبر مرخصی جی‌تی‌ای ۶ ارتش آمریکا">
<p class="blog-story-kicker">خبر · جی‌تی‌ای ۶ · فورت استوارت · آگوست ۲۰۲۶</p>
<p class="blog-lead">اول توی صفحهٔ اینستاگرام دیده می‌شود: یک برگهٔ رسمی روی تخته، امضای سرهنگ، و وسط متن نام <strong>جی‌تی‌ای</strong> که برای گیمر معمولی یعنی «اوه، این هم رفت تو بروشور نظامی». برای سرباز جوان یعنی چیز دیگر: اگر دوباره امضا کنی، شاید چهار روز آزاد بگیری — دقیقاً وقتی <strong>گرند تفث اتو ۶</strong> تازه منتشر شده و همه دربارهٔ لئونیدا حرف می‌زنند.</p>

<blockquote class="blog-story-pull">
<p>«مشوق ویژهٔ تمدید خدمت — گرند تفث اتو ۶ — مرخصی چهارروزه.» همان خطی که این روزها از ردیت تا شبکهٔ ایکس و کانال‌های طنز ارتش آمریکا دست‌به‌دست می‌شود.</p>
</blockquote>

<figure class="blog-story-frame">
  <picture>
    <source type="image/webp" srcset="/blog-media/gta6-army-memo.webp" />
    <img src="/blog-media/gta6-army-memo.jpg" width="513" height="577" alt="یادداشت تمدید خدمت یگان مهندسی فورت استوارت برای مرخصی جی‌تی‌ای ۶" loading="lazy" />
  </picture>
  <figcaption>همان یادداشتی که همه‌گیر شد: تمدید قرارداد بین ۱ آگوست تا ۱۴ نوامبر ۲۰۲۶ → مرخصی چهارروزه هم‌زمان با عرضهٔ جی‌تی‌ای ۶.</figcaption>
</figure>

<h2>خبر دقیقاً چیست؟</h2>
<p>طبق <a href="https://taskandpurpose.com/news/army-reenlistment-gta/" rel="noopener noreferrer" target="_blank">گزارش وب‌سایت نظامی تسک‌اندپرپاز</a> که از سخنگویان ارتش تأیید گرفته، فرماندهی <strong>گردان نهم مهندسی تیپ</strong> (<strong>9th Brigade Engineer Battalion</strong>) در <strong>فورت استوارت، جورجیا</strong> (<strong>Fort Stewart</strong>) برای سربازان واجد شرایطی که بین <strong>۱ آگوست تا ۱۴ نوامبر ۲۰۲۶</strong> دوباره قرارداد تمدید امضا کنند، یک <strong>مرخصی ویژهٔ ۴ روزه</strong> در نظر گرفته — مرخصی‌ای که عمداً هم‌زمان با انتشار <strong>جی‌تی‌ای ۶</strong> طراحی شده است.</p>
<p>این طرح سراسری ارتش نیست؛ فقط برای سربازان درجه‌دارِ فعال همان یگان است. یعنی اگر پشت لپ‌تاپ در تهران یا اصفهان نشستی، این بروشور برای تو نیست — ولی نشان می‌دهد راک‌استار با تاریخ <strong>۱۹ نوامبر ۲۰۲۶</strong> چقدر روی فرهنگ عام، حتی نظامی، اثر گذاشته.</p>

{_story_beats([
    (
        'یگان',
        'گردان نهم · فورت استوارت',
        'یگان مهندسی رزمی که سربازان مهندسی، مخابرات، منابع انسانی و پزشکی دارد. مشاور شغلی یگان ایده را به تیم فرماندهی داده: چیزی که با نسل جوان «حرف بزند».',
    ),
    (
        'پاداش',
        '۴ روز مرخصی',
        'سرباز و فرماندهی تاریخ را هماهنگ می‌کنند؛ در متن منتشرشده معمولاً پنجرهٔ ۲۰ تا ۲۳ نوامبر ۲۰۲۶ ذکر شده — یعنی یک روز بعد از عرضهٔ رسمی بازی.',
    ),
    (
        'واقعیت',
        '۲۰ از ۱۳۰',
        'طبق همان گزارش، تا دوشنبهٔ هفتهٔ خبر، ۲۰ نفر از حدود ۱۳۰ سرباز واجد شرایط برای ۲ تا ۶ سال دیگر امضا کرده‌اند. برای فرماندهی محلی، عدد شروع خوبی است.',
    ),
])}

<h2>چرا اینقدر همه‌گیر شد؟</h2>
<p>صفحه‌هایی مثل <strong>«لحظات عجیب ارتش آمریکا»</strong> و پست‌های اینستاگرامی مشابه (از جمله بازنشرهای گیمینگ) عکس یادداشت را پخش کردند؛ بعد ردیت، انجمن‌های جی‌تی‌ای و شبکهٔ ایکس نوبتشان شد. ترکیب «ارتش آمریکا» + «جی‌تی‌ای» برای الگوریتم و برای انسان هر دو غیرقابل‌مقاومت است: یا می‌خندند، یا تعجب می‌کنند، یا هر دو.</p>
<p>جزئیات ظاهراً با واقعیت می‌خواند: نام <strong>سرهنگ دوم رایان دی. هاجسون</strong> فرماندهٔ یگان، قالب یادداشت نظامی، و حتی تأیید نسبی از سوی ارتش. با این حال، هنوز بروشور به‌صورت یک سند عمومیِ رسمی روی سایت فورت استوارت آرشیو نشده؛ پس «تأییدشده از نظر محتوا» با «اسکن رسمی همه‌جا» فرق دارد.</p>

<h2>واکنش شبکهٔ ایکس، ردیت و نظامیان سابق</h2>
<p>جست‌وجوی مستقیم در شبکهٔ ایکس پراکنده است — بیشتر بازنشر تصویر صفحه و جوک تصویری است تا یک رشته‌پست واحد. در ردیت و کامنت‌های خبرنگاری‌ها سه دستهٔ تکرارشونده دیده می‌شود:</p>
<ul>
<li><strong>«برای نگه‌داشت نیرو عجیب نیست.»</strong> کهنه‌سربازها می‌گویند فرماندهی‌های محلی همیشه برای نگه‌داشتن نیرو جایزهٔ عجیب می‌سازند؛ جی‌تی‌ای ۶ فقط نسخهٔ ۲۰۲۶ همان داستان است.</li>
<li><strong>«۴ روز بعد از عرضه؟»</strong> بازی ۱۹ نوامبر می‌آید؛ مرخصی اغلب ۲۰ تا ۲۳ نوامبر است. یعنی اسپویل در خط زمان، نه لزوماً روز صفر.</li>
<li><strong>طنز تلخ:</strong> شوخی‌هایی مثل «امضا کن و بعد جی‌تی‌ای ۶ بد باشد» یا «فقط برای احمق‌هاست» — و در همان نفس، «ولش کن، من هم امضا می‌کردم.»</li>
</ul>
<p>خلاصه: اینترنت بیشتر از خود سند، <em>تصویرِ</em> سند را دوست دارد — جایی که جدی‌ترین نهاد دنیا، برای یک بازی جهان‌باز مرخصی می‌نویسد.</p>

<h2>برای ما که سرباز فورت استوارت نیستیم</h2>
<p>اگر دنبال <strong>جی‌تی‌ای ۶</strong> هستی، خبر ارتش فقط جوّ اضافه می‌کند؛ مسیر خرید عوض نمی‌شود. تاریخ رسمی راک‌استار همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی پلی‌استیشن ۵ و ایکس‌باکس سری است. برای قیمت اکانت قانونی، ظرفیت و ادیشن، این مسیرها را باز کن:</p>
<ul>
<li><a href="/landing/gta6">راهنمای جامع جی‌تی‌ای ۶</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقالهٔ کمپین — تاریخ انتشار تا قیمت</a></li>
<li><a href="/game/ps-gta6">مقایسهٔ قیمت اکانت قانونی جی‌تی‌ای ۶</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a> · <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></li>
</ul>

<h2>دو مسیر، یک تاریخ عرضه</h2>
{_story_split(
    'سرباز گردان نهم',
    'تمدید ۲ تا ۶ سال → مرخصی هماهنگ با فرماندهی → بازی در تعطیلات کوتاه. قیمت بازی برایش همان قیمت رسمی آمریکاست؛ موضوع اینجا زمان است، نه ظرفیت ایرانی.',
    'گیمر در ایران',
    'بدون قرارداد نظامی؛ فقط باید ظرفیت درست، ادیشن درست و فروشگاه معتبر. کورمگا فروشنده نیست — قیمت فروشگاه‌ها را در صفحهٔ مقایسه کن.',
)}
<p>برای گیمرها: <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a>.</p>

<p>منبع خبر: وب‌سایت نظامی تسک‌اندپرپاز (۱۸ آگوست ۲۰۲۶)، بازنشر رسانه‌های گیمینگ، دست‌به‌دست شدن در اینستاگرام و ردیت. تاریخ انتشار بازی: <a href="https://www.rockstagames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی جی‌تی‌ای ۶</a>.</p>

{_cta('ps-gta6', 'قیمت اکانت جی‌تی‌ای ۶ را همین حالا مقایسه کن')}

<h2>اشتباهاتی که این خبر هم گولت می‌زند</h2>
<ul>
<li>فکر کردن «ارتش آمریکا برای همه مرخصی گذاشت» — فقط یک یگان و فقط با تمدید قرارداد</li>
<li>عجله برای خرید اکانت فقط به‌خاطر جوّ خبر، بدون چک ظرفیت و ادیشن</li>
<li>انتظار داشتن مرخصی نظامی = دسترسی زودتر به بازی؛ عرضهٔ جهانی همان ۱۹ نوامبر است</li>
</ul>
</section>

{_faq_html([
    (
        'آیا کل ارتش آمریکا برای جی‌تی‌ای ۶ مرخصی دارد؟',
        'نه. فقط سربازان درجه‌دار گردان نهم مهندسی تیپ در فورت استوارت که در پنجرهٔ اعلام‌شده قرارداد را تمدید کنند.',
    ),
    (
        'مرخصی دقیقاً هم‌روز انتشار است؟',
        'در متن یادداشت معمولاً ۲۰ تا ۲۳ نوامبر ۲۰۲۶ آمده؛ بازی رسماً ۱۹ نوامبر منتشر می‌شود.',
    ),
    (
        'خبر تأیید شده است؟',
        'وب‌سایت نظامی تسک‌اندپرپاز از سخنگویان ارتش تأیید گرفته؛ با این حال سند هنوز مثل پروندهٔ رسمی همه‌جا منتشر نشده.',
    ),
    (
        'برای خرید اکانت جی‌تی‌ای ۶ در ایران چه کنم؟',
        'از راهنمای جامع جی‌تی‌ای ۶ شروع کن، ظرفیت را بخوان، بعد در صفحهٔ مقایسه قیمت فروشگاه‌ها را ببین.',
    ),
    (
        'کورمگا اکانت می‌فروشد؟',
        'خیر؛ شبکه معرفی مشتری به فروشگاه‌ها و مراکز نصب بازی است. خرید در سایت همان فروشگاه انجام می‌شود.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-gameplay-netflix',
        'title': 'GTA 6 gameplay review',
        'title_fa': 'نقد و بررسی جی‌تی‌ای ۶؛ گیم‌پلی رسمی GTA 6',
        'excerpt_fa': (
            'نقد و بررسی جی‌تی‌ای ۶ (GTA 6 / GTA VI) از نگاه تمدیدشده نت‌فلیکس: '
            'حدود ۲۶ دقیقه از PS5. هشت سیستمی که نحوه بازی را نسبت به GTA 5 عوض می‌کند.'
        ),
        'cover_image': 'https://coremega.ir/media/blog-media/gta6-netflix-cover.jpg',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="نقد و بررسی جی‌تی‌ای ۶">
<p class="blog-story-kicker">نقد و بررسی · جی‌تی‌ای ۶ · GTA 6 · نت‌فلیکس · ۲۸ اوت ۲۰۲۶</p>
<p class="blog-lead">این <strong>نقد و بررسی جی‌تی‌ای ۶</strong> است — همان <strong>GTA 6</strong> / <strong>GTA VI</strong>. راکستار ویدیوی رسمی <strong>Grand Theft Auto VI: An Extended Look</strong> را ۲۷ اوت ۲۰۲۶ اول روی نت‌فلیکس گذاشت؛ بعد همان فایل رفت روی یوتیوب راکستار. حدود ۲۶ دقیقه است. ضبط از <strong>PS5</strong>. این مطلب ترجمه نیست. هشت سیستمی است که از فوتیج رسمی و حرف راکستار درمی‌آید — و برای بازیکن چه معنایی دارد.</p>

<p class="blog-story-punch"><strong>هشت سیستم: جفت Jason و Lucia، دنیای زنده، Wanted شش‌ستاره، دزدی ماشین با Waink، Combat و Focus، Criminal Profile، فعالیت فرعی، و بیت‌های داستان داخل فوتیج.</strong></p>

<blockquote class="blog-story-pull">
<p>بازی ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series می‌آید. PC همزمان نیست. کورمگا فروشنده نیست؛ جدول قیمت اکانت قانونی را مقایسه می‌کند.</p>
</blockquote>

<h2>دو قهرمان به‌عنوان یک واحد</h2>
<p>سیستم: Jason و Lucia یک واحد کنترل‌پذیرند، نه دو کمپین جدا.</p>
<p>کار بازیکن: وقتی با هم‌اند، تعویض آنی است. یکی می‌راند؛ دیگری از صندلی عقب شلیک می‌کند. وقتی جدا می‌شوند، تعویض به سبک GTA 5 است؛ کندتر. در مأموریت برج، پیامک بین جفت روی صفحه می‌آید. Lucia شاتگان را یک‌دست می‌گیرد وقتی دست دیگر پر است. QTE پاشنه هم در درگیری نزدیک دیده شد.</p>
<p>نسبت به GTA 5: آنجا سه قهرمان جدا با تعویض جهانی داشتی. اینجا جفت، یک بدنهٔ تاکتیکی است.</p>
<p class="blog-story-punch"><strong>رابطه یک سیستم جدا از داستان است. وقت با هم — حتی سرقت — آن را تغذیه می‌کند. فقط مأموریت داستان ممکن است کافی نباشد. در کمپین، شریک جرم می‌مانند.</strong></p>
<p>این تفکیک را راب نلسون، هم‌رئیس Rockstar North، در مصاحبه با IGN گفته. داستان آن‌ها را کنار هم نگه می‌دارد. عمق رابطه را بازیکن با وقت در دنیای باز می‌سازد.</p>

<h2>تعامل با دنیا؛ سبک Red Dead Redemption 2</h2>
<p>سیستم: نگه داشتن تریگر + پرامپت زمینه‌ای. همان لایهٔ تعامل RDR2، در Vice City متراکم.</p>
<p>کار بازیکن: سگ را نوازش می‌کنی. بعد از سرقت فروشگاه، واکنش دنیا (کارما) جابه‌جا می‌شود. NPC اگر زیاد گوش بدهی یا دنبالش کنی، متوجه می‌شود. آپارتمان زندگی‌شده است: آبجو در یخچال، تبلیغ تمام‌صفحه تلویزیون مثل Angstipan. سقف کانورتیبل وسط رانندگی پایین می‌آید.</p>
<p>نسبت به GTA 5: آنجا دنیا بیشتر پس‌زمینه بود. اینجا پرامپت و توجه NPC بخشی از حلقهٔ بازی است.</p>
<p>نلسون به IGN گفته اگر نزدیک گروهی بایستی و کل حرف را بشنوی، اغلب برمی‌گردند. دنبال‌کردنِ نزدیک هم همان اثر را دارد.</p>

<h2>پلیس و سیستم Wanted</h2>
<p>سیستم: شش ستاره برگشته. پلیس روی مینی‌مپ پین نیست. برای دیدن‌شان Focus می‌خواهی. زیر ستاره‌ها آیکون است: چهره، لباس، ماشین، مسلح بودن. مینی‌مپ سه‌بعدی است.</p>
<p>کار بازیکن: بیرون رفتن از شعاع کافی نیست. لباس یا کلاه عوض کن، ماشین عوض کن، یا جفت را جدا کن. جرم بدون شاهد یا آلارم به پلیس نمی‌رسد. یک ستاره ساده است. سه ستاره در شهر شلوغ، اغلب بهتر است پیاده بروی. بعد تعقیب، ماشین را آتش می‌زنند و ون عوض می‌کنند.</p>
<p class="blog-story-punch"><strong>شش ستاره برگشته. هویت زیر ستاره‌ها می‌ماند. فرار یعنی عوض کردن شکل، نه فقط گاز دادن تا لبهٔ نقشه.</strong></p>
<p>نسبت به GTA 5: پنج ستاره و نقطهٔ پلیس روی مینی‌مپ. اینجا شناسایی توصیف‌محور است.</p>
<p>نلسون به IGN: شاهد یا آلارم لازم است. پلیس جفت را هم می‌شناسد؛ جدا شدن کمک می‌کند.</p>

<h2>دزدی ماشین</h2>
<p>سیستم: دکمهٔ جادویی hotwire برای هر ماشین نیست. دو مسیر دیده شد: شکستن شیشه در برابر Slim Jim. ماشین گران‌قیمت ابزار و پیشرفت می‌خواهد. از ابتدا می‌شود راننده را پیاده کرد.</p>
<p>کار بازیکن: اپ گوشی <strong>Waink</strong> ماشین را اسکن می‌کند. خروجی نلسون برای IGN: قفل، آلارم، ترکر، ارزش فروش در Pay n’ Spray یا فنس تخصصی، هزینه ثبت به نام خودت، و اینکه key cloner می‌خواهد یا Slim Jim کافی است.</p>
<p class="blog-story-punch"><strong>Waink قفل، آلارم، ترکر، ارزش فروش و نوع ابزار را می‌گوید. دزدی ماشین از یک دکمه تبدیل شده به تصمیم با ابزار.</strong></p>
<p>نسبت به GTA 5: مثلث بزن، برو. اینجا لایهٔ پیشرفت روی همان حلقهٔ کلاسیک سوار است.</p>

<h2>مبارزه و سیستم Focus</h2>
<p>سیستم: سوم‌شخص، به‌اضافهٔ دوربین سینمایی مرگ. Focus شبیه Dead Eye است: زمان کند می‌شود؛ نقاط ضعف (سر، دست، مفصل) مشخص می‌شوند.</p>
<p>کار بازیکن: Lucia بوکس. Jason کوله و حمل سلاح. استقامت melee ته می‌کشد. دنیا فقط تو را مسلح نکرده.</p>
<p>نسبت به GTA 5: آنجا قدرت بازیکن نسبت به همه جز پلیس بالا بود. نلسون به IGN گفته اینجا آدم‌های دیگر هم سلاح و انگیزه دارند. غیرقابل‌پیش‌بینی‌تر است.</p>

<h2>Criminal Profile</h2>
<p>سیستم: جدا از رابطه. جانشین معنوی Honor در RDR2. مسیر اجباری خوب/بد ندارد. واکنش دنیا را عوض می‌کند.</p>
<p>کار بازیکن: خشونت تکراری و بی‌دلیل پروفایل را کج می‌کند. پرتاب زباله در سطل، نشانهٔ مثبت داخل فوتیج است. دفاع از خود یا سرقت لازمِ مأموریت، همان فشار را نمی‌سازد.</p>
<p class="blog-story-punch"><strong>Criminal Profile از رابطه جداست. رابطه با وقت با هم بالا می‌رود. پروفایل جنایی با خشونتِ اضافه کج می‌شود. اجباری برای قدیس یا هیولا نیست.</strong></p>
<p>نلسون: اگر بزنی و فرار کنی و قبل از پلیس صحنه را ترک کنی و شلیک الکی نکنی، معمولاً مشکلی پیش نمی‌آید. انحراف وقتی است که مداوم از حد لازم فراتر بروی.</p>

<h2>فعالیت‌های فرعی</h2>
<p>سیستم: مینی‌گیم آمار کاراکتر را تغذیه می‌کند؛ وقت‌کشی خالی نیست. در فوتیج، پرتاب بسکتبال Focus را حدود ۲٪ بالا می‌برد.</p>
<p>کار بازیکن: قایق هوایی، اسکوتر، بسکتبال، غواصی، باشگاه، جت‌اسکی، شنا، کایاک، مسابقه پیست، سرقت مسلحانه، بوکس، موتور خاکی، بیس‌جامپ و چتر، کلاب و رقص، کشتی حیاط‌خلوت، استریپ‌کلاب، حمل‌ونقل عمومی. فهرست تصویری همان فوتیج: <a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی GTA 6</a>.</p>
<p>نسبت به GTA 5: آنجا خیلی از این‌ها تزئین بودند. اینجا به Focus و رابطه وصل می‌شوند.</p>
<p>راکستار اندازهٔ Leonida را حدود سه برابر Red Dead Redemption 2 گفته. نلسون یک پلی‌ترو داخلی حدود ۸۰ ساعت را ذکر کرده؛ این برآورد دولوپر است، نه عدد روی HUD.</p>

<h2>داستان و جهان داخل فوتیج</h2>
<p>این بخش بیت مأموریت داخل ویدیوی رسمی را باز می‌کند.</p>
{_story_beats([
    (
        'بیت ۱',
        'Pick-up برای Boobie Ike',
        'ورود به قلمرو گنگ، آسانسور، نوازش سگ، آزمایشگاه، درگیری. کالا برای Boobie هنوز پیش Jason است. پناه کوتاه در آپارتمان Rayman و فرار.',
    ),
    (
        'بیت ۲',
        'آپارتمان و Vice City',
        'رانندگی در شهر، آپارتمان زندگی‌شده، آماده شدن برای مهمانی Brian. چند دستبرد پمپ‌بنزین و فروشگاه با دستمال روی صورت.',
    ),
    (
        'بیت ۳',
        'پشت‌بام Brian Heder',
        'مهمانی پشت‌بام. فلش‌بک از شغلی که خراب شد. کار بزرگ‌تر، برای امشب. در فوتیج فقط یکی از جفت لازم است؛ انتخاب قطعی اعلام نشده.',
    ),
    (
        'بیت ۴',
        'فرار با Raul',
        'Lucia می‌راند. Jason شلیک می‌کند. تعقیب، کوچه، کم شدن حرارت. بعد ماشین را آتش می‌زنند و ون عوض می‌کنند.',
    ),
    (
        'بیت ۵',
        'برج Andres de Leon',
        'کار گارد برای افتتاحیه. جفت جدا می‌شود. سلاح Lucia گرفته می‌شود. گنگ سوم با تفنگ حمله می‌کند. Jason در طبقات ناتمام. پیامک بین جفت روی صفحه.',
    ),
])}
<p>ترافیک و کلاب متراکم است. شبکه اجتماعی داخل بازی کار می‌کند: اینفلوئنسر از صندوق عقب لایو می‌رود. مسافر در صندلی کناری اسکرول می‌کند.</p>

<h2>بعد از دیدن ویدیو چی؟</h2>
<p>مسیر خرید عوض نشده. ادیشن و ظرفیت را مشخص کن، بعد قیمت فروشگاه را همان روز ببین. کورمگا اکانت نمی‌فروشد.</p>
<ul>
<li><a href="/landing/gta6">خوشه اصلی جی‌تی‌ای ۶ — انتشار، ادیشن، قیمت</a></li>
<li><a href="/game/ps-gta6">مقایسه قیمت اکانت قانونی GTA 6</a></li>
<li><a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی GTA 6 از همان فوتیج</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — تاریخ تا قیمت</a></li>
<li><a href="/blog/khabar-gta-6-netflix-pasfarda">ساعت پخش نت‌فلیکس</a></li>
<li><a href="/blog/khabar-gta-6-netflix-saat-iran">یوتیوب به وقت ایران</a></li>
</ul>

{_cta('ps-gta6', 'جدول قیمت GTA 6 را همین حالا ببین')}

<p>منبع فوتیج: ویدیوی رسمی راکستار، <strong>Grand Theft Auto VI: An Extended Look</strong>، نت‌فلیکس ۲۷ اوت ۲۰۲۶ و یوتیوب راکستار. جزئیات Waink، رابطه، Criminal Profile و Wanted: مصاحبه راب نلسون با IGN. اندازه نقشه و پلی‌ترو حدود ۸۰ ساعت: حرف راکستار/نلسون. تاریخ عرضه: <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a>.</p>
</section>

{_faq_html([
    (
        'نقد و بررسی جی‌تی‌ای ۶ از کجا بخوانم؟',
        'همین مطلب نقد و بررسی جی‌تی‌ای ۶ (GTA 6 / GTA VI) از فوتیج رسمی نگاه تمدیدشده است. فعالیت‌های جانبی همان فوتیج صفحه جدا دارد. مسیر خرید از لندینگ جی‌تی‌ای ۶ شروع می‌شود.',
    ),
    (
        'نگاه تمدیدشده چند دقیقه بود و کجا ضبط شد؟',
        'صفحه نت‌فلیکس حدود ۲۶ دقیقه زده و نوشته گیم‌پلی از PS5 گرفته شده. اول نت‌فلیکس، بعد یوتیوب راکستار.',
    ),
    (
        'GTA 6 کی می‌آید؟',
        '۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S. نسخه PC همزمان نیست.',
    ),
    (
        'Waink چیست؟',
        'اپ اسکن ماشین روی گوشی داخل بازی. قفل، آلارم، ترکر، ارزش فروش، هزینه ثبت و نوع ابزار (Slim Jim یا key cloner) را نشان می‌دهد. این جزئیات را راکستار در مصاحبه با IGN گفته.',
    ),
    (
        'Criminal Profile مسیر خوب و بد اجباری است؟',
        'نه. جدا از سیستم رابطه است. واکنش دنیا را عوض می‌کند؛ مسیر اجباری قدیس یا هیولا ندارد.',
    ),
    (
        'برای خرید اکانت قانونی چه کنم؟',
        'از راهنمای جی‌تی‌ای ۶ شروع کن، ظرفیت و ادیشن را بخوان، بعد در صفحه مقایسه قیمت فروشگاه‌ها را ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-netflix-pasfarda',
        'title': 'GTA 6 Netflix Extended Look is this Thursday',
        'title_fa': 'پس‌فردا GTA 6 روی نت‌فلیکس؛ لیک کنسلش نکرد',
        'excerpt_fa': (
            'راکستار ۲۷ اوت Extended Look را اول روی نت‌فلیکس می‌ذاره، شش ساعت بعد '
            'روی یوتیوب. لیک سایبرلیک این برنامه را به‌هم نزد. ساعت ایران و فکت را اینجا جدا می‌کنیم.'
        ),
        'cover_image': 'https://coremega.ir/media/blog-media/gta6-netflix-cover.jpg',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="پس‌فردا GTA 6 روی نت‌فلیکس">
<p class="blog-story-kicker">خبر · جی‌تی‌ای ۶ · نت‌فلیکس · ۲۵ اوت ۲۰۲۶</p>
<p class="blog-lead">از سه‌شنبه تا پنجشنبه دو شب فاصله است. راکستار گفته تو همین پنجشنبه <strong>GTA 6</strong> را روی نت‌فلیکس نشون می‌ده. اسم رسمی‌ش <strong>Grand Theft Auto VI: An Extended Look</strong> است. لیک سایبرلیک این برنامه را کنسل نکرد.</p>

<p class="blog-story-punch"><strong>نسخه رسمی پس‌فردا می‌آد. کلیپ لیک مال بیلد تست بود. اینا یکی نیستن.</strong></p>

<blockquote class="blog-story-pull">
<p>نت‌فلیکس اول می‌بینه. شش ساعت بعد همان ویدیو می‌ره روی یوتیوب راکستار و سایت جی‌تی‌ای ۶. محتوا یکی است؛ صف جداست.</p>
</blockquote>

<h2>ساعت ایران دقیقاً چیه؟</h2>
<p>اعلام رسمی راکستار: پنجشنبه <strong>۲۷ اوت ۲۰۲۶</strong> ساعت ۳ بعدازظهر به وقت شرق آمریکا. به وقت تهران:</p>
<ul>
<li><strong>نت‌فلیکس:</strong> ۲۷ اوت، ۲۲:۳۰ — شب پنجشنبه</li>
<li><strong>یوتیوب و rockstargames.com/VI:</strong> ۲۸ اوت، ۴:۳۰ — صبح جمعه</li>
</ul>
<p>اگه اشتراک نداری، صبح جمعه رایگان می‌بینی. اگه اشتراک داری، netflix.com/GTAVI همان شب پنجشنبه.</p>

{_story_beats([
    (
        'چی قطعیه',
        'رویداد کنسل نشده',
        'تاریخ عرضه بازی همان ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید.',
    ),
    (
        'چی تازه فهمیدیم',
        '۲۶ دقیقه',
        'صفحه نت‌فلیکس طول را ۲۶ دقیقه زده و گیم‌پلی از PS5 گرفته شده. حدس ۵ دقیقه‌ای را کنار بگذار.',
    ),
    (
        'فرق با لیک',
        'منبع رسمی',
        'سایبرلیک از ۱۸ اوت کلیپ بیلد گذاشت. این ویدیو را خود راکستار پخش می‌کند. رابط کاربری و نسخه نهایی را از اینجا باید دید، نه از کلیپ هکر.',
    ),
])}

<h2>لیک کنسلش کرد؟ نه.</h2>
<p>از ۱۸ اوت سایبرلیک کلیپ گیم‌پلی پخش کرده و تیک‌تو از مایکروسافت و دیسکورد هویت خواسته. مهلت اطلاعات هنوز <strong>۴ سپتامبر</strong> است. جزئیات لیک را در <a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">گزارش سایبرلیک</a> بخوان.</p>
<p>بلومبرگ از یک ایمیل داخلی راکستار نوشته که کار روی بازی ادامه دارد و این لیک قرار نیست کیفیت عرضه را خراب کند. راکستار هنوز بیانیه عمومی برای گیمر نداده — حرف داخلی با اطلاعیه عمومی فرق دارد.</p>
<p class="blog-story-punch"><strong>تا وقتی راکستار خودش چیزی را نشان ندهد، کلیپ لیک نسخه نهایی نیست. پس‌فردا همان نشان‌دادن است.</strong></p>

<h2>بعد از دیدن ویدیو چی؟</h2>
<p>مسیر خرید عوض نمی‌شود: ادیشن استاندارد یا Ultimate، ظرفیت درست، فروشگاه واقعی. عدد دلار رسمی با تومان فروشگاه ایران یکی نیست.</p>
<ul>
<li><a href="/blog/khabar-gta-6-gameplay-netflix">نقد و بررسی جی‌تی‌ای ۶</a></li>
<li><a href="/blog/khabar-gta-6-netflix-saat-iran">یوتیوب کی می‌آد؟ ساعت ایران، نه PT</a></li>
<li><a href="/landing/gta6">راهنمای جی‌تی‌ای ۶ — ساعت، ادیشن، ظرفیت</a></li>
<li><a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">گزارش سایبرلیک</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>

{_cta('ps-gta6', 'جدول قیمت GTA 6 را همین حالا ببین')}

<p>منبع ساعت: اعلام رسمی راکستار و نت‌فلیکس برای ۲۷ اوت ۲۰۲۶. تاریخ عرضه: <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a>.</p>
</section>

{_faq_html([
    (
        'نت‌فلیکس اجباری است؟',
        'نه. شش ساعت بعد همان ویدیو رایگان روی یوتیوب راکستار و سایت رسمی می‌آید. به وقت تهران حدود ۴:۳۰ صبح جمعه ۲۸ اوت.',
    ),
    (
        'لیک سایبرلیک رویداد را کنسل کرد؟',
        'نه. نت‌فلیکس ۲۷ اوت سر جایش است و تاریخ عرضه ۱۹ نوامبر عوض نشده.',
    ),
    (
        'طول ویدیو چقدر است؟',
        'صفحه نت‌فلیکس ۲۶ دقیقه زده. جزئیات ساعت یوتیوب به وقت ایران در خبر جداست.',
    ),
    (
        'برای خرید اکانت قانونی چه کنم؟',
        'از راهنمای جی‌تی‌ای ۶ شروع کن، ظرفیت و ادیشن را بخوان، بعد در صفحه مقایسه قیمت فروشگاه‌ها را ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-netflix-saat-iran',
        'title': 'GTA 6 Extended Look YouTube time in Iran',
        'title_fa': 'نگاه تمدیدشده GTA 6؛ یوتیوب ۴:۳۰ بامداد ایران',
        'excerpt_fa': (
            'نت‌فلیکس پنجشنبه ۲۲:۳۰ به وقت ایران است. نسخه رایگان یوتیوب جمعه '
            '۴:۳۰ بامداد. صفحه نت‌فلیکس ۲۶ دقیقه زده؛ گیم‌پلی از PS5. '
            'خبر اصلی نت‌فلیکس را از دست نده.'
        ),
        'cover_image': '/blog-media/gta6-netflix-live-breakdown.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="ساعت ایران برای نگاه تمدیدشده GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · نت‌فلیکس · یوتیوب · ۲۷ اوت ۲۰۲۶</p>
<p class="blog-lead">راکستار نگاه تمدیدشده <strong>GTA 6</strong> را اول روی نت‌فلیکس می‌ذاره. اسم رسمی‌ش <strong>Grand Theft Auto VI: An Extended Look</strong> است. اگه اشتراک نداری، لازم نیست وسط شب بیداری بکشی برای لیست ساعت آمریکایی — نسخه رایگان یوتیوب <strong>جمعه ۴:۳۰ بامداد به وقت ایران</strong> است.</p>

<p class="blog-story-punch"><strong>نت‌فلیکس: پنجشنبه ۲۷ اوت، ۲۲:۳۰ تهران. یوتیوب و سایت راکستار: جمعه ۲۸ اوت، ۴:۳۰ بامداد. همین ویدیو، فقط صف جداست.</strong></p>

<blockquote class="blog-story-pull">
<p>صفحه نت‌فلیکس طول را <strong>۲۶ دقیقه</strong> زده و نوشته گیم‌پلی از <strong>PS5</strong> گرفته شده. این عدد حدس توییتر نیست.</p>
</blockquote>

<h2>ساعت ایران؛ بدون جدول خارجی</h2>
<p>خبر اصلی همین رویداد اینجاست: <a href="/blog/khabar-gta-6-netflix-pasfarda">پس‌فردا GTA 6 روی نت‌فلیکس</a>. اون مطلب فکت و لیک را جدا می‌کنه. این صفحه فقط برای این است که بدونی کی بیدار شی.</p>
<ul>
<li><strong>نت‌فلیکس:</strong> ۲۷ اوت، ۲۲:۳۰ — شب پنجشنبه</li>
<li><strong>یوتیوب راکستار و rockstargames.com/VI:</strong> ۲۸ اوت، ۴:۳۰ — صبح جمعه</li>
</ul>
<p>شش ساعت فاصله انحصاری نت‌فلیکس است. محتوا یکی است. اگه اشتراک نداری، صبح جمعه رایگان می‌بینی.</p>

{_story_beats([
    (
        'چی قطعیه',
        '۲۶ دقیقه از PS5',
        'لیست نت‌فلیکس طول و کنسول ضبط را گفته. تاریخ عرضه بازی همان ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید.',
    ),
    (
        'کجا ببین',
        'اول نت‌فلیکس، بعد یوتیوب',
        'netflix.com/GTAVI همان شب پنجشنبه. کانال YouTube راکستار و صفحه رسمی بازی صبح جمعه.',
    ),
    (
        'فرق با لیک',
        'این رسمی است',
        'سایبرلیک از ۱۸ اوت کلیپ بیلد گذاشت. این ویدیو را خود راکستار پخش می‌کند. لیک را با نگاه تمدیدشده قاطی نکن.',
    ),
])}

<h2>این نگاه تمدیدشده است، نه ترجمه رباتی</h2>
<p>اسم انگلیسی رویداد Extended Look است. یعنی نگاه طولانی‌تر از تریلر معمولی. تو کورمگا همان نگاه تمدیدشده می‌گوییم؛ ترجمه ماشینی را ملاک نگذار.</p>
<p class="blog-story-punch"><strong>تا وقتی راکستار خودش چیزی را نشان ندهد، کلیپ لیک نسخه نهایی نیست. این همان نشان‌دادن رسمی است.</strong></p>
<p>لیک کنسلش نکرد. جزئیات سایبرلیک را در <a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">گزارش سایبرلیک</a> بخوان. کات‌سین Lucia تو کلیپ شبانه جداست: <a href="/blog/khabar-gta-6-lucia-katesin">لیک شبانه و کات‌سین Lucia</a>. تعویض Lucia و Jason را تو <a href="/blog/khabar-gta-6-taaviz-lucia-jason">خبر تعویض شخصیت</a> ببین.</p>

<h2>بعد از دیدن ویدیو چی؟</h2>
<p>مسیر خرید عوض نمی‌شود. عجله برای اکانت فقط به‌خاطر جوّ ویدیو، بدون چک ظرفیت و ادیشن، همان تله قدیمی است.</p>
<ul>
<li><a href="/blog/khabar-gta-6-gameplay-netflix">نقد و بررسی جی‌تی‌ای ۶</a></li>
<li><a href="/blog/khabar-gta-6-netflix-pasfarda">خبر اصلی نت‌فلیکس — فکت، لیک، ساعت</a></li>
<li><a href="/landing/gta6">انتشار جی‌تی‌ای ۶ — تاریخ، پیش‌فروش، لوسیا</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تریلر تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a> · <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></li>
</ul>

{_cta('ps-gta6', 'جدول قیمت GTA 6 را همین حالا ببین')}

<p>منبع ساعت و طول: اعلام راکستار، صفحه نت‌فلیکس، و راهنمای پخش <a href="https://www.gamesradar.com/how-to-watch-the-gta-6-extended-look-netflix/" rel="noopener noreferrer" target="_blank">GamesRadar</a> برای ۲۷ اوت ۲۰۲۶. تاریخ عرضه: <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a>.</p>
</section>

{_faq_html([
    (
        'یوتیوب GTA 6 به وقت ایران کی می‌آید؟',
        'جمعه ۲۸ اوت ۲۰۲۶ حدود ۴:۳۰ بامداد به وقت تهران؛ همان ویدیوی نت‌فلیکس، شش ساعت بعد.',
    ),
    (
        'نت‌فلیکس اجباری است؟',
        'نه. اگه اشتراک نداری، صبح جمعه رایگان روی یوتیوب راکستار و سایت رسمی می‌بینی.',
    ),
    (
        'چند دقیقه است؟',
        'صفحه نت‌فلیکس ۲۶ دقیقه زده و نوشته گیم‌پلی از PS5 گرفته شده.',
    ),
    (
        'این همان لیک سایبرلیک است؟',
        'نه. نگاه تمدیدشده رسمی راکستار است. خبر اصلی و فرق با لیک را در مطلب نت‌فلیکس بخوان.',
    ),
    (
        'برای خرید اکانت قانونی چه کنم؟',
        'از راهنمای جی‌تی‌ای ۶ شروع کن، ظرفیت و ادیشن را بخوان، بعد در صفحه مقایسه قیمت فروشگاه‌ها را ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-cyberleek-lik-rockstar',
        'title': 'Cyberleek GTA 6 leak — Rockstar hunts the name',
        'title_fa': 'سایبرلیک GTA 6 رو لیک کرد؛ راکستار دنبال اسمشه',
        'excerpt_fa': (
            'از ۱۸ اوت سایبرلیک کلیپ گیم‌پلی GTA 6 می‌ذاره و می‌گه اگه دستگیر بشه '
            'کل بازی می‌ره رو نت. تیک‌تو از مایکروسافت و دیسکورد هویت می‌خواد. '
            'اینجا فکت، شایعه و شوی رمزارز را جدا می‌کنیم.'
        ),
        'cover_image': 'https://coremega.ir/blog-media/gta6-cyberleek-cover.jpg',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="لیک GTA 6 از سایبرلیک">
<p class="blog-story-kicker">خبر · جی‌تی‌ای ۶ · سایبرلیک · اوت ۲۰۲۶</p>
<p class="blog-lead">راکستار ده سال برای <strong>GTA 6</strong> سکوت ساخت. بعد از ۱۸ اوت یه اسم فیک نشست پشت بیلد قابل‌بازی و شروع کرد هر روز یه تیکه از بازی رو بندازه تو اینترنت. اسمش <strong>Cyberleek</strong>ئه. ما می‌گیم سایبرلیک.</p>

<blockquote class="blog-story-pull">
<p>استوری رایجی که می‌چرخه اینه: هکر راکستار رو زده، کل فایل بازی رو ریخته رو چند سرور، و هر صبح دستی جلوی انتشار خودکار رو می‌گیره. اگه دستگیرش کنن، GTA 6 مال همه‌ست.</p>
</blockquote>

<p class="blog-story-punch"><strong>این روایت داغه، ترسناکه، راحت فوروارد می‌شه. دقیقاً برای همین باید یه لحظه وایسی و بپرسی: کدوم قسمتش واقعیه، کدوم قسمتش ادعه؟</strong></p>

<figure class="blog-story-frame">
  <img src="/blog-media/gta6-cyberleek-banner.jpg" width="1024" height="475" alt="بنر CYBERLEEK با کاراکتر موز تاکتیکال و وضعیت SYSTEM ONLINE" loading="lazy" />
  <figcaption>داخل خود سایت سایبرلیک یه پازل داره که اگه انجامش بدی بهت تصاویر لیک‌شده رو نشون می‌ده. البته من تست کردم و نشون نداد.</figcaption>
</figure>

<h2>چیزی که دیگه نمی‌شه گفت شایعه اس</h2>
<p>کلیپ‌ها فیکِ ارزون نیستن. قیافه‌شون تریلر تبلیغاتی نیست. قیافه‌شون اینه که یکی واقعاً داره بازی می‌کنه: گشت تو وایس سیتی، تصادف، شوکر، پرواز. تو یکی از ویدیوها بازیکن با تیر روی دیوار می‌نویسه <strong>LEEK</strong>.</p>
<p class="blog-story-punch"><strong>یعنی این دیگه چند تا فایل ویدیوی دزدیده‌شده از سرور تست نیست. یکی نشسته داخل بیلد. یا بیلد دستشه، یا به کسی وصله که بیلد دستشه.</strong></p>
<p>راکستار هنوز بیانیه رسمی نداده. ولی مادر شرکتش، <strong>Take-Two</strong>، تو دادگاه نوشته «محتوای دزدیده‌شده». یعنی حداقل یه تیکه‌ش رو خودشون واقعی می‌دونن.</p>
<p>سهام شرکت تو دو روز حدود <strong>۲.۸ میلیارد دلار</strong> ریخت. بعد یه کم برگشت. برای غولی که بالای ۴۳ میلیارد می‌ارزه ورشکست نمی‌شه. برای غروری که ده سال گفته بود «هیچ‌کس بازی رو نمی‌بینه مگر ما بخوایم»، می‌خوره.</p>

{_story_beats([
    (
        'شروع',
        '۱۸ اوت ۲۰۲۶',
        'اولین کلیپ‌ها و تصویر نقشه اومد. تا چند روز بعد ۶–۷ ویدیو پخش شد. کاراکتر اصلیشون جیسون بود، نه لوسیا.',
    ),
    (
        'تعقیب',
        '۲۰ اوت · دادگاه نیویورک',
        'تیک‌تو از مایکروسافت و دیسکورد خواست تا ۴ سپتامبر آی‌پی، ایمیل، شماره و شناسه دستگاه بدن.',
    ),
    (
        'عرضه',
        '۱۹ نوامبر سر جاشه',
        'پیش‌نمایش رسمی ۲۷ اوت روی نت‌فلیکس کنسل نشده. تاریخ بازی هم عوض نشده.',
    ),
])}

<h2>مایکروسافت و دیسکورد وارد شدن</h2>
<p>۲۰ اوت تیک‌تو دو احضاریه <strong>DMCA</strong> داد. از مایکروسافت (گیت‌هاب، وان‌درایو، ایکس‌باکس) و از دیسکورد لاگ سرورها و اکانت‌هایی مثل CYBERLEEK و CINEMATICROCKSTAR رو خواسته. حتی اسم سرور ادیتورهای یه استریمر معروف هم وسط پرونده بود؛ خودش گفته هیچ کلیپی تو سرورش نبوده.</p>
<p class="blog-story-punch"><strong>این دیگه یه دی‌ام‌سی‌ای معمولی برای پاک کردن ویدیو نیست. این تور پهن کردنه. دارن می‌گردن طرف رو پیدا کنن.</strong></p>
<p>ایکس‌باکس گفته با تیک‌تو همکاری می‌کنه. مهلت تحویل اطلاعات: <strong>۴ سپتامبر ۲۰۲۶</strong>.</p>

<h2>همون تهدید معروف: اگه منو بگیرین، بازی می‌ره رو نت</h2>
<p>سایبرلیک — اگه همون سایت واقعاً مال خودش باشه — گفته بیلد کامل رو از خیلی وقت پیش داره. کپی‌ها رو چند درایو و سرور تو جاهایی که تیک‌تو بهشون نمی‌رسه. هر روز باید دستی انتشار رو کنسل کنه. اگه یه صبح بیدار نشه، کنسل‌کردن قطع می‌شه و ظرف چند روز GTA 6 میاد روی پی‌سی میلیون‌ها نفر.</p>
<p>کلاً همون ترفند سینمایی «اگه من نرم، بمب منفجر می‌شه».</p>
<p class="blog-story-punch"><strong>مشکل اینه که هنوز هیچ مدرک عمومی نیست که کل بازی واقعاً روی اون سرورها باشه. داستان لو نرفته. پایان لو نرفته. لوسیا تو کلیپ‌ها نیست. سورس‌کد نیومده بیرون.</strong></p>
<p>حتی یکی از سایت‌هایی که اول این تهدید رو درشت زد، بعداً نوشت این تیکه خاص رو بقیه جعل کردن و بستن به اسم سایبرلیک.</p>

{_story_split(
    'اگه تهدید واقعی باشه',
    'یکی بیلد کامل رو مثل مین کاشته. گرفتنش ممکنه فایل رو آزاد کنه. این همون کابوس راکستاره.',
    'اگه شوی تبلیغاتی باشه',
    'دارن راکستار رو می‌ترسونن تا توکن داغ بمونه. این از خودِ هک هم کثیف‌تره — و فعلاً محتمل‌تر به نظر می‌رسه.',
)}

<h2>مانیفست حق گیمر؛ زیرش کیوآرکد رمزارز</h2>
<p>سایبرلیک می‌گه برای حق بازیکن می‌جنگه: پیش‌خرید دیجیتال ممنوع، دی‌ال‌سی تقلبی ممنوع، وقتی سرور مُرد پچ آفلاین بده. روی کاغذ خیلیا با این حرفا حال می‌کنن. راکستار برای GTA 6 جعبه می‌فروشه با <strong>کد دانلود</strong>، نه دیسک واقعی. نسخه ۱۰۰ دلاری هم محتوای اضافه داره.</p>
<p>ولی کمپین <strong>Stop Killing Games</strong> که دقیقاً برای زنده موندن بازی‌ها ساخته شده، گفت اینا هکرن و دارن با بهانه مانیفست توکن می‌فروشن.</p>
<p>زیر همون ویدیوها لینک توکن سولانا <strong>$CYBERLEEK</strong>ه. تاریخ ساخت توکن <strong>۱۵ اوت</strong>ه — سه روز قبل از ترکیدن لیک‌ها. فقط تو روز ۱۸ اوت حدود <strong>۱۱.۸ میلیون دلار</strong> روش معامله شد. بعد با همون توکن رأی می‌گیرن کلیپ بعدی کدوم باشه.</p>
<p class="blog-story-punch"><strong>این اعتراض نیست. این قیف فروشه. اول فایل می‌ذارن که همه نگاه کنن، بعد می‌گن اگه می‌خوای تیکه بعدی بیاد، توکن بخر.</strong></p>
<p>سایبرلیک گروه هکری معروف و قدیمی هم نیست. یه پرسونای جدید اواسط اوت ۲۰۲۶ئه. معلوم نیست یه نفره یا چند نفر. شایعه نفوذ از راکستار هند و فروش ۵۰ میلیون دلاری بیلد هم فعلاً مدرک عمومی نداره.</p>
<p>این ماجرا جدا از هک ۲۰۲۲ و <strong>Arion Kurtaj / Lapsus$</strong> است. اون پرونده مال یه بیلد خیلی اولیه بود و ربط تأییدشده‌ای به سایبرلیک ندارد.</p>

<h2>برای ما که می‌خوایم بازی رو بخریم</h2>
<p>لیک تاریخ عرضه را عوض نکرده. <strong>۱۹ نوامبر ۲۰۲۶</strong> هنوز سر جاشه. پیش‌نمایش رسمی راکستار <strong>۲۷ اوت روی نت‌فلیکس</strong> است. مسیر خرید هم همان است: ادیشن درست، ظرفیت درست، فروشگاه واقعی.</p>
<ul>
<li><a href="/blog/khabar-gta-6-netflix-pasfarda">پس‌فردا GTA 6 روی نت‌فلیکس</a></li>
<li><a href="/blog/khabar-gta-6-netflix-saat-iran">یوتیوب GTA 6؛ ساعت ایران</a></li>
<li><a href="/landing/gta6">راهنمای جامع جی‌تی‌ای ۶</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقالهٔ کمپین — تاریخ انتشار تا قیمت</a></li>
<li><a href="/game/ps-gta6">مقایسهٔ قیمت اکانت قانونی جی‌تی‌ای ۶</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a> · <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></li>
</ul>
<p>حواست به لینک «دانلود بیلد کامل» باشه. بخشیش بدافزاره. طعمه دوم روی لاشه طعمه اول.</p>

{_cta('ps-gta6', 'قیمت اکانت جی‌تی‌ای ۶ را همین حالا مقایسه کن')}

<h2>اشتباهاتی که این خبر گولت می‌زنه</h2>
<ul>
<li>فکر کردن سایبرلیک یه گروه جاافتاده امنیت سایبریه — پرسونای جدیده، هویتش معلوم نیست</li>
<li>باور کردن که کل فایل GTA 6 حتماً روی سرور آماده انتشاره — هنوز ثابت نشده</li>
<li>عجله برای خرید اکانت فقط به‌خاطر جوّ لیک، بدون چک ظرفیت و ادیشن</li>
<li>کلیک روی لینک دانلود بیلد کامل — معمولاً بدافزار یا کلاهبرداریه</li>
</ul>

<p>تا ۲۳ اوت ۲۰۲۶ هویت سایبرلیک پیدا نشده. بازداشتی اعلام نشده. کل بازی روی نت نریخته. تریلر نتفلیکس کنسل نشده.</p>
<p class="blog-story-punch"><strong>سایبرلیک راکستار رو هک کرد یا نکرد — هنوز معلوم نیست. ولی تایملاین و افکار عمومی رو قطعاً هک کرده. و برای یه توکن سولانا، همین کافی بود.</strong></p>

<p>منبع‌ها: گزارش‌های PC Gamer، Kotaku، Mashable و Dexerto در اوت ۲۰۲۶. تاریخ عرضه بازی: <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a>.</p>
</section>

{_faq_html([
    (
        'سایبرلیک کیست؟',
        'یک اسم ناشناس که از ۱۸ اوت ۲۰۲۶ کلیپ گیم‌پلی GTA 6 پخش کرده. هویتش معلوم نیست و گروه هکری قدیمی تأییدشده‌ای نیست.',
    ),
    (
        'آیا کل بازی واقعاً لیک شده؟',
        'نه. تا اینجا کلیپ و نقشه بیرون آمده. ادعای فایل کامل روی چند سرور ثابت نشده.',
    ),
    (
        'راکستار چه کار کرده؟',
        'تیک‌تو از مایکروسافت و دیسکورد هویت خواسته و ویدیوها را با DMCA پایین می‌کشد. مهلت اطلاعات ۴ سپتامبر است.',
    ),
    (
        'تاریخ انتشار GTA 6 عوض شده؟',
        'نه. ۱۹ نوامبر ۲۰۲۶ سر جایش است. نگاه تمدیدشده ۲۷ اوت روی نت‌فلیکس هم کنسل نشده.',
    ),
    (
        'برای خرید اکانت قانونی چه کنم؟',
        'از راهنمای جی‌تی‌ای ۶ شروع کن، ظرفیت را بخوان، بعد در صفحه مقایسه قیمت فروشگاه‌ها را ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gta-6-cyberleek-d135a052',
        'title': 'What the Return to Lucia GTA 6 leak actually means',
        'title_fa': 'لیک جدید GTA 6 درباره لوسیا واقعاً چی می‌گه؟',
        'excerpt_fa': (
            'در یکی از کلیپ‌های منتسب به سایبرلیک، مأموریت «Return to Lucia» دیده شده. '
            'این سرنخ مهمه، اما دسترسی به نسخه کامل GTA 6 رو ثابت نمی‌کنه؛ فکت و ادعا رو جدا بررسی می‌کنیم.'
        ),
        'cover_image': 'https://coremega.ir/media/blog/gta6-cyberleek-lucia-page-cover-c27caa165e.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="توضیح لیک جدید GTA 6 و لوسیا">
<p class="blog-story-kicker">خبر · GTA 6 · لوسیا · سایبرلیک · اوت ۲۰۲۶</p>
<p class="blog-lead">یک کلیپ تازه از <strong>GTA 6</strong> منتشر شده که آخرش روی صفحه می‌نویسه: <strong>Return to Lucia</strong>؛ یعنی «برگرد پیش لوسیا». همین یک جمله باعث شده بعضی‌ها بگن سایبرلیک نسخه کامل بازی رو در اختیار داره. اما این نتیجه‌گیری هنوز جلوتر از مدرکه.</p>

<p class="blog-story-punch"><strong>خلاصه خبر اینه: کلیپ نشان می‌ده لوسیا در همان مأموریت یا بخش حضور دارد؛ ولی هنوز نه خود لوسیا دیده شده، نه معلومه افشاکننده می‌تونه با او بازی کنه، نه ثابت شده کل GTA 6 دستشه.</strong></p>

<h2>اصل ماجرا از کجا شروع شد؟</h2>
<p>حدود یک هفته است شخص یا گروهی با نام <strong>Cyberleek</strong> کلیپ‌های کوتاه گیم‌پلی منتشر می‌کنه. بیشتر این کلیپ‌ها بازی را از زاویه جیسون نشان می‌دن. لوسیا، شخصیت اصلی دوم بازی، تا حالا جلوی دوربین این کلیپ‌ها نیومده بود.</p>
<p>در پایان یکی از ویدیوهای جدید، یک هدف مأموریت روی صفحه ظاهر می‌شه: <strong>Return to Lucia</strong>. ساده‌ترین برداشت اینه که جیسون باید به محل لوسیا برگرده. پس احتمالاً لوسیا در ساختار همان مأموریت حضور دارد.</p>

<figure class="blog-story-frame">
  <img src="/media/blog/gta6-cyberleek-nail-salon-5075c67ea1.webp" width="1024" height="576" alt="شخصیتی در سالن ناخن در تصویری از GTA 6" loading="lazy" />
  <figcaption>نمایی از دنیای GTA 6؛ این تصویر به‌تنهایی مدرکی برای ادعای دسترسی سایبرلیک به نسخه کامل بازی نیست.</figcaption>
</figure>

<figure class="blog-story-frame">
  <img src="/media/blog/gta6-cyberleek-lucia-prison-42d09702e2.webp" width="840" height="473" alt="لوسیا با لباس زندان در تصویری از GTA 6" loading="lazy" />
  <figcaption>لوسیا یکی از دو شخصیت اصلی GTA 6 است؛ حضور او در داستان رسمی تأیید شده، اما کلیپ تازه هنوز گیم‌پلی او را نشان نمی‌دهد.</figcaption>
</figure>

<h2>این نوشته چه چیزی را ثابت می‌کنه؟</h2>
<ul>
<li>بیلدی که در کلیپ دیده می‌شه، به داده یا مرحله‌ای اشاره دارد که لوسیا داخل آن تعریف شده.</li>
<li>کلیپ‌ها احتمالاً فقط ویدیوی تبلیغاتی از قبل آماده‌شده نیستند و نشانه‌های یک بیلد قابل‌بازی را دارند.</li>
<li>کسی که کلیپ را ضبط کرده، دست‌کم به بخشی از گیم‌پلی جیسون دسترسی داشته.</li>
</ul>

<h2>چه چیزی هنوز ثابت نشده؟</h2>
<ul>
<li>هیچ کلیپ عمومی، بازی کردن با لوسیا را نشان نداده.</li>
<li>عبارت «برگرد پیش لوسیا» به‌تنهایی ثابت نمی‌کنه همه مراحل یا فایل کامل بازی در دسترسه.</li>
<li>معلوم نیست این بیلد چقدر قدیمیه و چقدر با نسخه نهایی فرق داره.</li>
<li>Rockstar و Take-Two اصالت همین کلیپ مشخص را به‌صورت عمومی تأیید نکرده‌اند.</li>
</ul>

<p class="blog-story-punch"><strong>فرق مهم همین‌جاست: «لوسیا در داده‌های این مأموریت وجود دارد» با «سایبرلیک به کل بازی و گیم‌پلی لوسیا دسترسی دارد» یکی نیست.</strong></p>

<figure class="blog-story-frame">
  <img src="/media/blog/gta6-cyberleek-lucia-gym-1f848d19ef.webp" width="840" height="473" alt="لوسیا هنگام تمرین بوکس در تصویری از GTA 6" loading="lazy" />
  <figcaption>تصویر لوسیا در باشگاه؛ تصاویر داخل این مطلب برای فهم خبرند و مدرک دسترسی سایبرلیک به نسخه کامل بازی محسوب نمی‌شن.</figcaption>
</figure>

<h2>پس چرا سایبرلیک لوسیا را نشان نمی‌ده؟</h2>
<p>دو احتمال جدی وجود داره. شاید واقعاً به گیم‌پلی لوسیا دسترسی نداره و فقط بخشی از بازی با جیسون را اجرا می‌کنه. احتمال دوم اینه که لوسیا را عمداً نگه داشته تا توجه بیشتری جمع کنه.</p>
<p>این احتمال دوم بی‌دلیل نیست. طبق گزارش <a href="https://www.gamesradar.com/games/grand-theft-auto/new-gta-6-leaks-suggest-cyberleek-has-access-to-lucia-as-fans-become-even-more-convinced-they-have-rockstars-full-game-in-their-hands/" rel="noopener noreferrer" target="_blank">GamesRadar</a>، سایبرلیک انتشار کلیپ‌ها را به تبلیغ رمزارز و حتی فروش فضای تبلیغاتی وصل کرده. وقتی هر کلیپ پول و توجه می‌سازه، منتشرکننده دلیلی نداره همه چیز را یک‌جا نشان بده.</p>

<h2>واکنش Take-Two و Xbox چی بوده؟</h2>
<p>Rockstar هنوز بیانیه عمومی مستقیمی درباره این موج منتشر نکرده. با این حال، Take-Two برای شناسایی فرد یا افراد پشت انتشار محتوا از مایکروسافت و Discord اطلاعات خواسته. مدیر فنی Xbox هم گفته مایکروسافت برای حفاظت از آثار و مالکیت معنوی با Take-Two و Rockstar همکاری می‌کنه.</p>
<p>این پیگیری حقوقی نشان می‌ده شرکت موضوع را جدی گرفته؛ اما حتی این هم ثابت نمی‌کنه ادعای «نسخه کامل بازی» درست است. ممکنه بخشی از یک بیلد قابل‌بازی لو رفته باشه و همچنان فایل کامل در اختیار افشاکننده نباشه.</p>

<h2>نتیجه‌ای که فعلاً می‌شه گرفت</h2>
<p>سرنخ «Return to Lucia» مهمه، چون ارتباط کلیپ با یک مأموریت دارای لوسیا را نشان می‌ده. ولی برای ادعای بزرگ‌تر باید خود گیم‌پلی لوسیا، منوی انتخاب شخصیت یا بخش‌های مستقل او دیده بشه.</p>
<p class="blog-story-punch"><strong>تا وقتی چنین مدرکی نیاد، دقیق‌ترین جمله اینه: سایبرلیک احتمالاً به یک بیلد قابل‌بازی و بخشی مرتبط با لوسیا دسترسی دارد؛ دسترسی به نسخه کامل GTA 6 هنوز فقط یک ادعاست.</strong></p>

<p>برای اطلاعات رسمی بازی سراغ <a href="/landing/gta6">راهنمای جامع GTA 6</a> برو. نزدیک انتشار هم قیمت و موجودی <a href="/game/ps-gta6">اکانت قانونی GTA 6</a> را بین فروشگاه‌ها مقایسه کن.</p>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'آیا سایبرلیک گیم‌پلی لوسیا را منتشر کرده؟',
        'نه. کلیپ مورد بحث فقط هدف مأموریت «Return to Lucia» را نشان می‌دهد و خود لوسیا در گیم‌پلی دیده نمی‌شود.',
    ),
    (
        'آیا این کلیپ ثابت می‌کند کل GTA 6 لو رفته؟',
        'نه. این سرنخ دسترسی به بخشی از یک بیلد قابل‌بازی را محتمل می‌کند، اما نسخه کامل بازی را ثابت نمی‌کند.',
    ),
    (
        'Rockstar لیک را تأیید کرده؟',
        'Rockstar بیانیه عمومی مستقیمی نداده؛ Take-Two برای شناسایی منتشرکننده از مایکروسافت و Discord کمک خواسته است.',
    ),
    (
        'آیا تاریخ انتشار GTA 6 تغییر کرده؟',
        'این لیک به‌تنهایی هیچ تغییری در تاریخ رسمی انتشار ایجاد نکرده است.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-lucia-katesin',
        'title': 'New GTA 6 leak: nighttime Vice City police chase and Lucia cutscene',
        'title_fa': 'لیک شبانه GTA 6؛ تعقیب پلیس و کات‌سین Lucia',
        'excerpt_fa': (
            'GamesRadar از کلیپ حدود یک‌ونیم دقیقه‌ای سایبرلیک نوشته: دزدی ماشین، '
            'تعقیب شبانه در Vice City، بعد یه کات‌سین کوتاه از Lucia. فکت را از شایعه جدا می‌کنیم.'
        ),
        'cover_image': '/media/blog/cover-aa1274f330-8a9e912f36.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="لیک شبانه GTA 6 و تعقیب پلیس">
<p class="blog-story-kicker">خبر · GTA 6 · سایبرلیک · اوت ۲۰۲۶</p>
<p class="blog-lead">نزدیک پیش‌نمایش نت‌فلیکس <strong>GTA 6</strong>، <a href="https://www.gamesradar.com/games/grand-theft-auto/new-gta-6-leak-takes-to-the-streets-of-vice-city-for-a-chaotic-nighttime-police-chase-and-teases-a-cutscene-featuring-lucia/" rel="noopener noreferrer" target="_blank">GamesRadar</a> از یک کلیپ تازه نوشته. شب است، ماشین دزدیده می‌شه، پلیس می‌آد، ته ویدیو <strong>Lucia</strong> تو یه کات‌سین کوتاه ظاهر می‌شه.</p>

<p class="blog-story-punch"><strong>این خبر رسمی راکستار نیست. توصیف یک کلیپ منتسب به سایبرلیک است. لینک فایل لیک این‌جا نمی‌ذاریم.</strong></p>

<h2>تو کلیپ چی دیده می‌شه؟</h2>
<p>GamesRadar می‌گه کلیپ حدود <strong>یک دقیقه و نیم</strong> است و واترمارک <strong>Cyberleek</strong> روش است. شروعش همان حرکت آشنای سری است: شیشه را می‌شکنه، راننده را می‌کشه بیرون، سوار می‌شه.</p>
<p>شب است و محله خلوت. رانندگی نامنظم است؛ ترافیک می‌سازه و نزدیکه تصادف بشه. بعد از رد شدن از یک تقاطع، پلیس وارد می‌شه و تعقیب سرعت می‌گیره. نرده می‌شکنه، ماشین‌ها به هم می‌سایند.</p>
<p>ته کلیپ یه کات‌سین کوتاه از Lucia می‌آد. GamesRadar نوشته Lucia کسی را به‌خاطر رانندگی افتضاح صدا می‌زنه؛ احتمالاً همان شخصیتی که تو آن تیکه بازی می‌کنی.</p>

<p class="blog-story-punch"><strong>چی قطعیه: یه کلیپ گیم‌پلی شبانه با تعقیب پلیس و کات‌سین Lucia گزارش شده. چی شایعه است: اینکه این نسخه نهایی است، یا کل بازی دست سایبرلیک است.</strong></p>

<blockquote class="blog-story-pull">
<p>راکستار گفته آماده‌سازی بیشتر از چیزی که می‌خواستن طول کشیده، ولی می‌خوان از انتظار طرفدارها بالاتر بزنن. اسپویل ممکنه تجربه بازی را خراب کنه؛ امیدوارن تا <strong>۱۹ نوامبر</strong> صبر کنید و خودتان بازی را ببینید.</p>
</blockquote>
<p>این حرف را GamesRadar به‌عنوان پاسخ راکستار به موج لیک‌ها آورده؛ نه تأیید رسمی همین یک کلیپ.</p>

<h2>بعدش چی؟</h2>
<p>GamesRadar نوشته راکستار با حکم دادگاه سراغ Discord رفته. هنوز حرکت رسمی بعدی اعلام نشده؛ اگه لیک‌ها ادامه پیدا کنه، فشار حقوقی بیشتر می‌شه.</p>
<p>عدد «پانزدهمین لیک» را خود GamesRadar گفته. ما جداگانه نشمردیم.</p>
<p>پس‌زمینه سایبرلیک را تو <a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">خبر هویت و لیک سایبرلیک</a> بخوان. فرق کلیپ لیک با ویدیوی رسمی نت‌فلیکس اینجاست: <a href="/blog/khabar-gta-6-netflix-pasfarda">پس‌فردا GTA 6 روی نت‌فلیکس</a>. ساعت یوتیوب به وقت ایران: <a href="/blog/khabar-gta-6-netflix-saat-iran">۴:۳۰ بامداد جمعه</a>. تعویض Lucia و Jason وسط تعقیب را تو <a href="/blog/khabar-gta-6-taaviz-lucia-jason">این خبر</a> ببین.</p>
<p>تاریخ عرضه هنوز <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. مسیر خرید قانونی: <a href="/landing/gta6">راهنمای جی‌تی‌ای ۶</a>. نزدیک لانچ، قیمت اکانت را تو <a href="/game/ps-gta6">جدول مقایسه GTA 6</a> ببین.</p>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'این کلیپ رسمی راکستار است؟',
        'نه. GamesRadar آن را به‌عنوان لیک منتسب به سایبرلیک گزارش کرده، نه تریلر رسمی.',
    ),
    (
        'Lucia تو این کلیپ بازی می‌شه؟',
        'GamesRadar نوشته Lucia ته ویدیو در یک کات‌سین کوتاه می‌آید؛ این همان گیم‌پلی قابل‌کنترل Lucia نیست.',
    ),
    (
        'تاریخ انتشار GTA 6 عوض شده؟',
        'نه. همان ۱۹ نوامبر ۲۰۲۶ روی پلی‌استیشن ۵ و Xbox Series X|S است.',
    ),
    (
        'فایل لیک را از کجا بگیرم؟',
        'این‌جا لینک فایل لیک نمی‌گذاریم. برای خرید قانونی، راهنمای جی‌تی‌ای ۶ و جدول قیمت را ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-taaviz-lucia-jason',
        'title': 'How switching between GTA 6’s two protagonists works',
        'title_fa': 'تعویض Lucia و Jason وسط تعقیب GTA 6 چطوره؟',
        'excerpt_fa': (
            'گیم‌اسپات از مجله Dazed نوشته: تو GTA 6 می‌تونی بین Lucia و Jason '
            'جابه‌جا بشی؛ حتی وسط تعقیب. فکت مصاحبه را از شایعه لیک جدا می‌کنیم.'
        ),
        'cover_image': '/blog-media/gta-6-lucia-jason-bar.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="تعویض Lucia و Jason در GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · Lucia · Jason · اوت ۲۰۲۶</p>
<p class="blog-lead"><a href="https://www.gamespot.com/articles/how-switching-between-gta-6s-two-protagonists-works/" rel="noopener noreferrer" target="_blank">گیم‌اسپات</a> از شماره پاییز ۲۰۲۶ مجله <strong>Dazed</strong> نوشته. تیم <strong>Rockstar</strong> گفته تو <strong>GTA 6</strong> می‌تونی بین <strong>Lucia Caminos</strong> و <strong>Jason Duval</strong> جابه‌جا بشی — حتی وسط تعقیب.</p>

<p class="blog-story-punch"><strong>این از مصاحبه تیم راکستار اومده، نه از کلیپ لیک. لینک فایل لیک این‌جا نمی‌ذاریم.</strong></p>

<h2>وسط بازی چی کار می‌کنه؟</h2>
<p>می‌تونی با هم به‌عنوان زوج بازی کنی، یا جدا تو <strong>لئوندیا</strong> خرابکاری راه بندازی. گیم‌اسپات نوشته تو کل بازی هم آزادانه بین Jason و Lucia می‌پری.</p>
<p>مثالش اینه: Jason تو بزرگراه رانندگی می‌کنه، تو با Lucia روی صندلی شاگرد با گوشی داخل بازی ور می‌ری. اوضاع که خراب شد — تو GTA معمولاً می‌شه — بازی روان جابه‌جا می‌کنه: با Jason از ترافیک رد شو، با Lucia شلیک کن.</p>
<p>گیم‌اسپات نوشته بعدش می‌تونن سوار جت‌اسکی بشن و تو آفتاب بغل هم باشن؛ توصیف خودش «ازدواج خونین» است، نه جمله رسمی راکستار.</p>

<p class="blog-story-punch"><strong>چی قطعیه: تعویض دوطرفه و مثال بزرگراه از Dazed به روایت گیم‌اسپات آمده. چی شایعه است: اینکه دکمه دقیق چیست، یا تعویض همیشه بدون هیچ کات است.</strong></p>

<h2>با GTA 5 چه فرقی داره؟</h2>
<p>تو <strong>GTA 5</strong> سه نفر بود: Franklin، Michael و Trevor. تقریباً هر لحظه می‌شد عوض کرد؛ دوربین زوم می‌کرد بیرون و می‌رفت سراغ نفر بعدی.</p>
<p>این‌جا دو نفرند و زوج‌اند، نه فقط هم‌دستی. Dazed نوشته قصه روی رابطه عاشقانه و جنایی تمرکز داره و انتخاب‌هات عاقبت داره. گیم‌اسپات می‌گه تعویض GTA 6 روان‌تر از زوم ماهواره‌ای GTA 5 به نظر می‌رسه؛ تا لانچ خودمون بازی نکردیم.</p>

<h2>این مصاحبه است، لیک نیست</h2>
<p>کلیپ‌هایی که این روزها می‌چرخه داستان جداست. اگه کات‌سین Lucia تو تعقیب شبانه را می‌خوای، برو <a href="/blog/khabar-gta-6-lucia-katesin">لیک شبانه GTA 6</a>.</p>
<p>سایبرلیک کیه را تو <a href="/blog/khabar-gta-6-cyberleek-lik-rockstar">خبر هویت سایبرلیک</a> نوشتیم. نگاه نت‌فلیکس رسمی راکستاره؛ با لیک یکی نیست. ساعت پخش: <a href="/blog/khabar-gta-6-netflix-pasfarda">پس‌فردا GTA 6 روی نت‌فلیکس</a> و <a href="/blog/khabar-gta-6-netflix-saat-iran">یوتیوب به وقت ایران</a>.</p>
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. خبر اصلی لانچ، پیش‌فروش و لوسیا اینجاست: <a href="/landing/gta6">انتشار جی‌تی‌ای ۶</a>.</p>
<ul>
<li><a href="/landing/gta6">انتشار جی‌تی‌ای ۶ — تاریخ، پیش‌فروش، لوسیا</a></li>
<li><a href="/blog/khabar-gta-6-lucia-katesin">لیک شبانه GTA 6</a></li>
<li><a href="/blog/khabar-gta-6-netflix-pasfarda">پس‌فردا GTA 6 روی نت‌فلیکس</a></li>
<li><a href="/blog/khabar-gta-6-netflix-saat-iran">یوتیوب GTA 6؛ ساعت ایران</a></li>
<li><a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی GTA 6</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'می‌شه بین Lucia و Jason جابه‌جا شد؟',
        'بله. گیم‌اسپات از مجله Dazed نوشته تو GTA 6 می‌توانی آزادانه بین این دو جابه‌جا شوی؛ حتی وسط تعقیب.',
    ),
    (
        'مثل GTA 5 است؟',
        'ایده تعویض آشناست، ولی این‌جا دو نفرند و زوج‌اند. گیم‌اسپات گفته روان‌تر از زوم ماهواره‌ای GTA 5 به نظر می‌رسد؛ دکمه دقیق اعلام نشده.',
    ),
    (
        'این خبر از لیک آمده؟',
        'نه. منبع گیم‌اسپات مصاحبه تیم Rockstar در مجله Dazed است، نه کلیپ لیک. لینک فایل لیک نمی‌گذاریم.',
    ),
    (
        'تاریخ انتشار GTA 6 عوض شده؟',
        'نه. همان ۱۹ نوامبر ۲۰۲۶ روی پلی‌استیشن ۵ و Xbox Series X|S است.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'khabar-gta-6-faaliat-janebi',
        'title': 'GTA 6 side activities from the Extended Look',
        'title_fa': 'فعالیت‌های جانبی GTA 6 که نگاه تمدیدشده نشون داد',
        'excerpt_fa': (
            'گیمزرادار از فوتیج رسمی نگاه تمدیدشده، فعالیت‌های جانبی GTA 6 را ردیف کرده. '
            'چتر، باشگاه، اسکوتر و بقیه را با همان فریم‌ها می‌چینیم؛ حدس را از فکت جدا.'
        ),
        'cover_image': '/blog-media/gta6-side-parachute.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="فعالیت‌های جانبی GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · نگاه تمدیدشده · ۲۸ اوت ۲۰۲۶</p>
<p class="blog-lead">نگاه تمدیدشده <strong>GTA 6</strong> فقط تعقیب و سرقت نبود. وسطش Lucia از برج می‌پره و چتر باز می‌کنه، Jason تو حیاط بسکت می‌زنه، اسکوتر برقی از کنار رد می‌شه. <a href="https://www.gamesradar.com/games/grand-theft-auto/gta-6-side-activities/" rel="noopener noreferrer" target="_blank">گیمزرادار</a> همان فوتیج رسمی را بخش‌بخش چیده. ما هم همان فریم‌ها را می‌ذاریم، نه جای‌خالی «اعتبار تصویر». نقد و بررسی جی‌تی‌ای ۶ از همان فوتیج تو <a href="/blog/khabar-gta-6-gameplay-netflix">مطلب نقد گیم‌پلی</a> است. هاب انتشار و قیمت: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

<p class="blog-story-punch"><strong>اینا از فوتیج رسمی نت‌فلیکس‌ان، نه از کلیپ لیک. لیست کامل لانچ نیست. چیزی که تو ویدیو دیده شد فکت است؛ بقیه حدس است.</strong></p>

<blockquote class="blog-story-pull">
<p>بازی ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series می‌آید. PC همزمان نیست. کورمگا فروشنده نیست.</p>
</blockquote>

<h2>چی تو نگاه تمدیدشده دیده شد؟</h2>
{_story_beats([
    (
        'قطعیه',
        'از خود فوتیج',
        'قایق هوایی، جت‌اسکی، کایاک، اسکوتر برقی، بسکتبال، غواصی، باشگاه، تلویزیون، مسابقه خاکی، سرقت ماشین، سرقت مسلحانه، کشتی حیاط، موتور خاکی، چتر از برج، کلاب، میدان تیر.',
    ),
    (
        'حدسه',
        'گیمزرادار نوشته، راکستار نگفته',
        'حالت ۳ علیه ۳ بسکتبال تأیید نشده. کاربرد هدست VR معلوم نیست. تعداد پیست و تعداد کلاب را کسی اعلام نکرده.',
    ),
    (
        'منبع عکس',
        'همان صفحه گیمزرادار',
        'سقوط با چتر نجات کاور همان مطلب است. بقیه فریم‌ها هم از همان مقاله برداشته شده؛ فوتیج رسمی نگاه تمدیدشده.',
    ),
])}

<h2>ورزش آبی</h2>
{_side_shot('airboat', 'قایق هوایی GTA 6 روی آب باتلاقی', 'قایق هوایی وسط آبی که پر از تمساح به نظر می‌رسه.')}
<p>تو فوتیج قایق هوایی روی آب باتلاقی دیده شد. جت‌اسکی و کایاک هم تو اقیانوس بود. اگه از خشکی خسته شدی، حداقل همین سه تا راه آبی قطعیه.</p>

<h2>اسکوتر برقی</h2>
{_side_shot('scooter', 'شخصیت GTA 6 سوار اسکوتر برقی', 'اسکوتر برقی تو شهر؛ ماشین تنها وسیله نیست.')}
<p>حمل‌ونقل هنوز حول ماشین است، ولی تو نگاه تمدیدشده چند نفر سوار اسکوتر برقی بودن. گیمزرادار نوشته می‌شه اجاره و شارژ کرد. این توصیف گیمزراداره، نه متن رسمی راکستار.</p>

<h2>بسکتبال</h2>
{_side_shot('basketball', 'Jason در حال پرتاب بسکتبال جلوی خانه ساحلی', 'Jason جلوی خانه ساحلی حلقه می‌زنه.')}
<p>یه کلیپ کوتاه از Jason جلوی خانه ساحلی حلقه می‌زنه. نقد گیم‌پلی نوشته پرتاب بسکتبال Focus را حدود ۲٪ بالا می‌برد. یعنی مینی‌گیم تزئین خالی نیست.</p>
<p>گیمزرادار گفته امیدواره حالت ۳ علیه ۳ هم بیاد. این امید نویسنده است؛ تو فوتیج دیده نشد.</p>

<h2>غواصی و شنا</h2>
{_side_shot('dive', 'غواصی GTA 6 کنار سفره ماهی', 'غواص با لباس مرطوب کنار سفره ماهی.')}
<p>شنا و غواصی برگشته. تو فوتیج کسی با لباس مرطوب کنار سفره ماهی شنا می‌کرد. دلفین هم تو تریلر بود. اینکه با چند جور حیوان دریایی غواصی می‌کنی، حدس گیمزراداره.</p>

<h2>باشگاه</h2>
{_side_shot('gym', 'Lucia در حال وزنه زدن در باشگاه GTA 6', 'Lucia وزنه می‌زنه؛ تو فوتیج پرامپت دکمه هم دیده شد.')}
<p>یکی از حرف‌های راکستار اینه که غذا روی ظاهر Jason و Lucia اثر می‌ذاره. پس باشگاه بی‌دلیل نیست. Extended Look Lucia را وزنه می‌زنه نشون داد و پرامپت دکمه هم بود. جزئیات خواب، وزن و اپ سلامت تو <a href="/blog/خبر-gta-6-جی-تی-ای-6-خواب-وزن">خبر خواب و وزن GTA 6</a> است. بقیه دستگاه‌ها هنوز دیده نشده.</p>

<h2>هدست VR</h2>
{_side_shot('vr', 'شخصیتی پشت پنجره با هدست واقعیت مجازی در GTA 6', 'هدست VR پشت پنجره دیده شد. کاربردش هنوز معلوم نیست.')}
<p>یه نفر پشت پنجره هدست VR گذاشته. همین فکت است. گیمزرادار حدس زده «وقت شخصی» بوده. راکستار نگفته با این هدست چی کار می‌کنی.</p>

<h2>تلویزیون داخل بازی</h2>
{_side_shot('tv', 'تبلیغ مسخره مغز روی تلویزیون داخل GTA 6', 'تبلیغ داخل بازی روی تلویزیون؛ جزئیاتش عمداً اغراق‌شده است.')}
<p>تو آپارتمان می‌شه نشست و تبلیغ و برنامه داخل بازی دید. تو فوتیج یه تبلیغ فست‌فود مسخره و یه مستند طبیعت بود. هر دو خیلی جزئی بودن.</p>

<h2>مسابقه ماشین</h2>
{_side_shot('race', 'مسابقه خاکی ماشین در GTA 6', 'مسابقه روی پیست خاکی؛ حداقل یک مینی‌گیم مسابقه دیده شد.')}
<p>علاوه بر دزدی ماشین، یه مینی‌گیم مسابقه روی پیست خاکی دیده شد. چند پیست هست را کسی اعلام نکرده. فعلاً می‌دونیم حداقل یکی هست.</p>

<h2>دزدی ماشین</h2>
{_side_shot('carjack', 'Lucia با دستمال صورت ماشین را آتش می‌زند', 'Lucia با دستمال روی صورت؛ دنیا بیشتر یادش می‌مونه.')}
<p>سرقت ماشین برگشته، ولی گیمزرادار نوشته باید مواظب‌تر باشی چون دنیا بیشتر یادش می‌مونه. دستمال روی صورت تو همین فریم هم هست. جزئیات Waink را تو <a href="/blog/khabar-gta-6-gameplay-netflix">نقد گیم‌پلی</a> نوشتیم.</p>

<h2>سرقت مسلحانه</h2>
{_side_shot('robbery', 'Jason و Lucia با ماسک در GTA 6', 'جفت با ماسک؛ تو فوتیج فروشگاه مشروب هم دیده شد.')}
<p>ماسک می‌ذاری و مغازه می‌زنی. تو فوتیج Jason و Lucia یه فروشگاه مشروب را گرفتن. یعنی جرم فرعی فقط مأموریت داستان نیست.</p>

<h2>کشتی حیاط‌خلوت</h2>
{_side_shot('wrestle', 'Jason وسط رینگ حیاط در GTA 6', 'Jason تو رینگ حیاط پرتاب می‌شه.')}
<p>تو فوتیج Jason وسط یه رینگ حیاط پرتاب می‌شد. اگه از تیراندازی خسته شدی، این یکی هم بین فعالیت‌هاست.</p>

<h2>موتور خاکی</h2>
{_side_shot('dirtbike', 'مسابقه موتور خاکی در GTA 6', 'چند موتور خاکی روی پیست؛ ممکنه مسابقه جدا باشد.')}
<p>چند موتور خاکی روی یه پیست دیده شد. گیمزرادار گفته شاید مسابقه بزرگ‌تر هم باشد. خود پیست فکت است؛ مقیاس مسابقه هنوز حدس است.</p>

<h2>سقوط با چتر نجات</h2>
{_side_shot('basejump', 'Lucia در حال پرش از برج در GTA 6', 'Lucia از بالای برج می‌پره؛ بعد چتر باز می‌شه.')}
<p>همین صحنه کاور مطلب گیمزرادار هم هست: Lucia از برج می‌پره، سقوط آزاد، بعد چتر. یعنی بیس‌جامپ فقط یه شات سینمایی نیست؛ تو لیست فعالیت‌ها جا دارد. گیمزرادار امیدواره مینی‌گیم جدا هم داشته باشه. آن بخش امید است.</p>
{_side_shot('parachute', 'Lucia با چتر نجات بالای Vice City', 'همان سقوط با چتر نجات؛ فریم کاور همان مقاله گیمزرادار.')}

<h2>کلاب</h2>
{_side_shot('club', 'Jason در ورودی کلاب GTA 6', 'ورود به کلاب؛ استریپ‌کلاب هم برگشته.')}
<p>کلاب و رقص برگشته. استریپ‌کلاب هم هست و تو فوتیج پول پاشیدن روی رقصنده‌ها دیده شد. گیمزرادار گفته لئونیدا پر از کلاب می‌شه. این برداشت نویسنده است؛ تعداد کلاب اعلام نشده.</p>

<h2>میدان تیر</h2>
{_side_shot('range', 'Lucia در میدان تیر GTA 6', 'Lucia تو میدان تیر به سیبل پشت ساختمان شلیک می‌کنه.')}
<p>Lucia تو میدان تیر به سیبل‌هایی شلیک می‌کرد که از پشت ساختمان بالا می‌اومدن. گیمزرادار نوشته برای تمرین رفلکس قبل از کار بزرگ به درد می‌خوره. خود صحنه فکت است؛ اینکه مینی‌گیم جداست یا فقط تمرین، هنوز جدا اعلام نشده.</p>

<p class="blog-story-punch"><strong>گیمزرادار گفته هنوز دنبال فعالیت تازه است و این صفحه را آپدیت می‌کنه. تا آپدیت بعدی، ملاک همان فوتیج رسمی است نه شایعه توییتر.</strong></p>

<h2>بعد از دیدن لیست چی؟</h2>
<p>مسیر خرید عوض نمی‌شود. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را ببین.</p>
<ul>
<li><a href="/landing/gta6">خوشه اصلی جی‌تی‌ای ۶ — انتشار، ادیشن، قیمت</a></li>
<li><a href="/blog/khabar-gta-6-gameplay-netflix">نقد و بررسی جی‌تی‌ای ۶</a></li>
<li><a href="/blog/خبر-gta-6-جی-تی-ای-6-خواب-وزن">خواب و وزن لوسیا و جیسون</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — تاریخ تا قیمت</a></li>
<li><a href="/blog/khabar-gta-6-netflix-pasfarda">ساعت پخش نت‌فلیکس</a></li>
<li><a href="/game/ps-gta6">مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>

{_cta('ps-gta6', 'جدول قیمت GTA 6 را همین حالا ببین')}

<p>منبع فهرست و عکس‌ها: <a href="https://www.gamesradar.com/games/grand-theft-auto/gta-6-side-activities/" rel="noopener noreferrer" target="_blank">مقاله گیمزرادار درباره فعالیت جانبی GTA 6</a>، ۲۸ اوت ۲۰۲۶. فریم‌ها از همان صفحه برداشته شده؛ فوتیج رسمی نگاه تمدیدشده. تاریخ عرضه: <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a>.</p>
</section>

{_faq_html([
    (
        'این لیست همه فعالیت‌های GTA 6 است؟',
        'نه. فقط چیزهایی است که تو نگاه تمدیدشده دیده شد. نقد و بررسی جی‌تی‌ای ۶ صفحه جداست. گیمزرادار گفته این فهرست را با مورد تازه به‌روز می‌کند.',
    ),
    (
        'سقوط با چتر نجات از کجا آمده؟',
        'از همان مقاله گیمزرادار. کاور مطلب Lucia را بالای شهر با چتر نشان می‌دهد؛ بخش بیس‌جامپ پرش از برج است.',
    ),
    (
        'حالت ۳ علیه ۳ بسکتبال قطعی است؟',
        'نه. تو فوتیج فقط پرتاب حلقه دیده شد. ۳ علیه ۳ امید گیمزرادار است.',
    ),
    (
        'این از لیک سایبرلیک است؟',
        'نه. منبع فوتیج رسمی نگاه تمدیدشده است. لینک فایل لیک نمی‌گذاریم.',
    ),
    (
        'برای خرید اکانت قانونی چه کنم؟',
        'از راهنمای جی‌تی‌ای ۶ شروع کن، ظرفیت و ادیشن را بخوان، بعد در صفحه مقایسه قیمت فروشگاه‌ها را ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_SLEEP_WEIGHT_SLUG,
        'title': 'GTA 6 health app tracks Jason and Lucia sleep and weight',
        'title_fa': 'GTA 6 واقعی می‌شه؛ خواب و وزن لوسیا و جیسون',
        'excerpt_fa': (
            'گیمزرادار از حرف Rob Nelson به TGG نوشته: اپ سلامت داخل GTA 6 '
            'خواب لوسیا و جیسون را می‌سنجه و روی ریکاوری اثر می‌ذاره. وزن و عضله هم مثل San Andreas می‌مونه — نه عدد تومان.'
        ),
        'cover_image': '/media/blog/cover-8dea976ab4-158b32c384.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="خواب و وزن لوسیا و جیسون در GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · سلامت · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">اگه عادت داری بگی «یه دست دیگه» تا ساعت سه صبح، <strong>GTA 6</strong> ممکنه کمی زیادی واقعی بشه. <a href="https://www.gamesradar.com/games/grand-theft-auto/gta-6-is-a-bit-too-real-for-me-rockstar-will-punish-you-if-jason-and-lucia-dont-get-a-good-nights-sleep-we-track-lots-of-things/" rel="noopener noreferrer" target="_blank">گیمزرادار</a> از حرف <strong>Rob Nelson</strong> — مسئول توسعه Rockstar North — به کانال <strong>TGG</strong> نوشته: تو بازی یه اپ سلامت هست که خواب <strong>Lucia</strong> و <strong>Jason</strong> را می‌سنجه.</p>

<p class="blog-story-punch"><strong>این از مصاحبه است، نه از کلیپ لیک. لینک فایل لیک این‌جا نمی‌ذاریم. عدد تومان هم نمی‌سازیم.</strong></p>

<h2>اپ سلامت چی کار می‌کنه؟</h2>
<p>Nelson گفته اپ می‌گه خسته‌ای یا خوابت کامل بوده. همان حالت روی ریکاوری بعضی ویژگی‌ها اثر می‌ذاره. جمله‌اش اینه: کلی چیز را ردگیری می‌کنیم.</p>
<p>گیمزرادار نوشته تنبیه بی‌خوابی داخل بازی، قبل از تنبیه بی‌خوابی خودت برای GTA، یعنی هنر از زندگی کپی می‌کنه. این شوخی نویسنده است، نه جمله راکستار.</p>

<p class="blog-story-punch"><strong>چی قطعیه: اپ سلامت، وضعیت استراحت، و اثر روی ریکاوری از زبان Nelson به روایت گیمزرادار آمده. چی شایعه است: درصد دقیق، دکمه، یا اینکه بی‌خوابی مأموریت را قفل می‌کنه.</strong></p>

<h2>وزن و عضله؛ آشنا، ولی جلوتر</h2>
<p><strong>GTA San Andreas</strong> وزن CJ را با فست‌فود و باشگاه عوض می‌کرد. <strong>Red Dead Redemption 2</strong> هم وزن Arthur را داشت؛ ریش و کثیفی هم اگر رسیدگی نمی‌کردی می‌اومد.</p>
<p>گیمزرادار می‌گه GTA 6 چند پله جلوتر رفته. اگه زیاد بخوری، Lucia و Jason کمی چاق می‌شن؛ تو بعضی اسکرین‌شات هم دیده می‌شه. خود منبع نوشته باید خیلی زیاد بخوری تا معلوم بشه.</p>
<p>برعکسش هم هست: عضله اگر نگهش نداری می‌ره. باشگاه تو نگاه تمدیدشده بی‌دلیل نبود؛ همان فریم‌ها تو <a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی GTA 6</a> است.</p>

<h2>چی راکستار قطع کرد؟</h2>
<p>خرید مواد و پر کردن یخچال خانه Jason و Lucia را تیم آزمایش کرده و برداشته؛ می‌گفتن مکانیک شلوغ می‌شه. گیمزرادار این را جدا نوشته. پس شبیه‌سازی زندگی کامل سوپرمارکت نیست.</p>
<p>همان مطلب گیمزرادار چند سیستم دیگر را هم کنار خواب آورده: بنزین زدن ماشین، تغییر قیافه بعد از شب‌بیداری جرمی، و اسکرول تو فید اجتماعی داخل بازی. اینا گزارش گیمزرادار است از حرف‌های راکستار؛ جزئیات دکمه را ما حدس نمی‌زنیم.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید. کورمگا فروشنده نیست.</p>
</blockquote>

<h2>این یعنی برای خرید چی؟</h2>
<p>هیچ‌کدام از این سیستم‌ها ادیشن یا ظرفیت را عوض نمی‌کنه. مسیر همان است: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی از نگاه تمدیدشده</a></li>
<li><a href="/blog/khabar-gta-6-taaviz-lucia-jason">تعویض Lucia و Jason</a></li>
<li><a href="/blog/{GTA6_WEAPONS_NPC_SLUG}">اسلحه و واکنش مردم شهر</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'این خبر رسمی است یا لیک؟',
        'گزارش گیمزرادار از مصاحبه Rob Nelson با TGG است، نه کلیپ لیک. لینک فایل لیک نمی‌گذاریم.',
    ),
    (
        'بی‌خوابی تو GTA 6 تنبیه دارد؟',
        'Nelson گفته اپ سلامت می‌گوید خسته‌ای یا نه و روی ریکاوری بعضی ویژگی‌ها اثر می‌گذارد. درصد و قفل مأموریت اعلام نشده.',
    ),
    (
        'وزن مثل San Andreas است؟',
        'ایده آشناست. گیمزرادار نوشته زیاد خوردن Lucia و Jason را چاق می‌کند و عضله اگر نگهداری نشود می‌رود. باید خیلی زیاد بخوری تا دیده شود.',
    ),
    (
        'باید یخچال خانه را پر کنم؟',
        'نه. راکستار سیستم خرید مواد و پر کردن یخچال را آزمایش کرد و برداشت چون مکانیک شلوغ می‌شد.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'عدد تومان ثابت اینجا نمی‌نویسیم. ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_WEAPONS_NPC_SLUG,
        'title': 'GTA 6 visible guns make NPCs react, not GTA 5 magic inventory',
        'title_fa': 'GTA 6 شاتگان از هوا درنمیاد؛ مردم فاصله می‌گیرن',
        'excerpt_fa': (
            'گیمزرادار از حرف Rob Nelson به TGG نوشته: تو GTA 6 دو کلت مخفی '
            'همراهته؛ سلاح بلند روی کمر یا تو دست دیده می‌شه و مردم واکنش می‌دن. عدد تومان نمی‌سازیم.'
        ),
        'cover_image': '/blog-media/gta6-weapons-npc-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="اسلحه و واکنش مردم در GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · اسلحه · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">تو <strong>GTA 5</strong> می‌شد جلوی جمعیت شاتگان بکشی و انگار هیچی نشده. تو <strong>GTA 6</strong> این قصه تمومه. <a href="https://www.gamesradar.com/games/grand-theft-auto/rockstar-boss-says-gta-6-doesnt-just-let-you-easily-walk-around-with-guns-because-gta-5s-approach-doesnt-work-at-this-resolution/" rel="noopener noreferrer" target="_blank">گیمزرادار</a> از حرف <strong>Rob Nelson</strong> — مسئول توسعه Rockstar North — به کانال <strong>TGG</strong> نوشته: آدم‌های شهر اسلحهٔ دیده را می‌بینن و واکنش می‌دن.</p>

<p class="blog-story-punch"><strong>این از مصاحبه است، نه از کلیپ لیک. لینک فایل لیک این‌جا نمی‌ذاریم. عدد تومان هم نمی‌سازیم.</strong></p>

{_story_frame(
    src='/blog-media/gta6-weapons-npc-cover.webp',
    alt='خیابان شبانه با نئون؛ از پشت کسی با سلاح بلند روی کمر بین عابرها راه می‌رود',
    caption='اسلحه دیگر تو جیب نامرئی نیست. این تصویر توضیحی است، اسکرین رسمی Rockstar نیست.',
)}

<h2>چقدر اسلحه همراهته؟</h2>
<p>Nelson گفته همیشه دو کلت مخفی همراهته. دو سلاح بلند هم می‌تونی برداری؛ ولی هر دو روی کمر جا نمی‌شه. یکی می‌ره پشت، دومی باید تو دست باشد.</p>
<p>گیمزرادار همین را از مصاحبه با TGG آورده. جملهٔ انگلیسی را اینجا کپی نمی‌کنیم؛ معنی‌اش همین است.</p>

{_story_frame(
    src='/blog-media/gta6-weapons-carry.webp',
    alt='دو پنل: دو کلت مخفی در برابر یک سلاح بلند روی کمر و یکی در دست',
    caption='چپ: دو کلت مخفی. راست: یک سلاح بلند روی کمر، دومی تو دست. از حرف Nelson به روایت گیمزرادار.',
)}

<p class="blog-story-punch"><strong>چی قطعیه: دو کلت مخفی، دو سلاح بلند که هر دو روی کمر نمی‌روند، و اینکه سلاح بلند دیده می‌شود. چی شایعه است: دکمه، ظرفیت خشاب، یا اینکه پلیس از جیب زنگ می‌زند.</strong></p>

<h2>مردم کی فاصله می‌گیرن؟</h2>
<p>اگه سلاح بلند فقط روی کمر باشد، Nelson گفته معمولاً اوکی است. اگه همان سلاح را تو دست بگیری، مردم خوششان نمی‌آید و فاصله می‌گیرند.</p>
<p>گیمزرادار نوشته رفتار آدم‌های شهر تو GTA 6 باید باورپذیرتر از GTA 5 باشد. تو پنج، شاتگان از هوا درمی‌اومد و کسی محل نمی‌گذاشت. Nelson گفته اینجا کار نمی‌کند.</p>

{_story_frame(
    src='/blog-media/gta6-weapons-npc-react.webp',
    alt='دو پنل: سلاح روی کمر و عابرهای آرام در برابر سلاح در دست و مردمی که فاصله می‌گیرند',
    caption='روی کمر: مردم رد می‌شن. تو دست: فاصله می‌گیرن. فکت مصاحبه است؛ زنگ اضطراری را از این صفحه درنمی‌آریم.',
)}

<h2>این همان موج خواب و وزن است</h2>
<p>همان مصاحبهٔ Nelson با TGG است که <a href="/blog/{GTA6_SLEEP_WEIGHT_SLUG}">خواب و وزن Lucia و Jason</a> را ازش نوشتیم. زاویه این‌بار اسلحه و نگاه مردم است، نه اپ سلامت.</p>
<p>از پیش‌نمایش کریتورها جزئیات اضافه نمی‌سازیم. این مطلب فقط همان نقل گیمزرادار است.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید. کورمگا فروشنده نیست.</p>
</blockquote>

<h2>این یعنی برای خرید چی؟</h2>
<p>این سیستم ادیشن یا ظرفیت را عوض نمی‌کنه. مسیر همان است: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_SLEEP_WEIGHT_SLUG}">خواب و وزن لوسیا و جیسون</a></li>
<li><a href="/blog/khabar-gta-6-faaliat-janebi">فعالیت‌های جانبی از نگاه تمدیدشده</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'این خبر رسمی است یا لیک؟',
        'گزارش گیمزرادار از مصاحبه Rob Nelson با TGG است، نه کلیپ لیک. لینک فایل لیک نمی‌گذاریم.',
    ),
    (
        'تو GTA 6 چند تا اسلحه همراه داری؟',
        'Nelson گفته دو کلت مخفی همیشه همراه است. دو سلاح بلند هم می‌شود برداشت؛ یکی روی کمر، دومی باید در دست باشد.',
    ),
    (
        'اگه سلاح را روی کمر بگذارم مردم فرار می‌کنند؟',
        'به روایت گیمزرادار اگر سلاح بلند روی کمر باشد معمولاً مشکلی نیست. در دست گرفتن همان سلاح مردم را وادار به فاصله گرفتن می‌کند.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'عدد تومان ثابت اینجا نمی‌نویسیم. ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': DUNE_SOLO_SLUG,
        'title': 'Dune Awakening solo mode is survival, not The Last of Us',
        'title_fa': 'Dune: Awakening تک‌نفره می‌شه؛ Last of Us نیست',
        'excerpt_fa': (
            'گیمزرادار از حرف Joel Bylos در Gamescom نوشته: حالت تک‌نفره '
            'Dune: Awakening برای بقای تنها خوب است، نه جایگزینی The Last of Us. عدد تومان نمی‌سازیم.'
        ),
        'cover_image': '/media/blog/cover-2f68af42a8-6e2cedeb36.webp',
        'game_ids': ['ps-dune-awakening'],
        'body_fa': f"""
<section class="blog-story" aria-label="حالت تک‌نفره Dune: Awakening">
<p class="blog-story-kicker">خبر · Dune: Awakening · Funcom · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">اگه می‌خوای <strong>Arrakis</strong> را تنها بگردی، Funcom دارد همان بازی آنلاین را تک‌نفره می‌کند. <a href="https://www.gamesradar.com/games/survival/dune-awakening-lead-says-the-mmo-can-be-a-really-great-solo-experience-but-if-players-expect-it-to-be-like-the-last-of-us-theyre-probably-barking-at-the-wrong-tree/" rel="noopener noreferrer" target="_blank">گیمزرادار</a> از حرف <strong>Joel Bylos</strong> — مدیر خلاق Funcom — در <strong>Gamescom</strong> نوشته: این حالت برای بقای تنها خوب است. جایگزینی <strong>The Last of Us</strong> نیست.</p>

<p class="blog-story-punch"><strong>این مصاحبه است، نه لیک. عدد تومان نمی‌سازیم. تاریخ دقیق روز را از این مطلب درنمی‌آریم؛ گیمزرادار نوشته همراه عرضهٔ کنسول، اواخر همین ماه.</strong></p>

<h2>Bylos دقیقاً چی گفته؟</h2>
<p>گفته اگه این ماه بازی را برداری و دنبال تجربهٔ بقای تک‌نفره باشی، مشکلی نیست. اگه انتظار داری مثل The Last of Us باشد، ژانر را قاطی کرده‌ای. با انتظار درست از سبک بقا، راضی می‌شی.</p>
<p>گیمزرادار این را از مصاحبهٔ Gamescom آورده. جملهٔ انگلیسی را اینجا کپی نمی‌کنیم؛ معنی‌اش همین است.</p>

<p class="blog-story-punch"><strong>چی قطعیه: حالت تک‌نفره، حرف Bylos دربارهٔ بقا در برابر Last of Us، و اینکه ساختنش سخت بوده. چی شایعه است: ساعت دقیق لانچ کنسول، یا اینکه داستان سینمایی Naughty Dog می‌شود.</strong></p>

<h2>چرا ساختنش سخت بوده؟</h2>
<p>طرفدارها سفر در اقتباس Funcom از رمان‌های <strong>Frank Herbert</strong> را تنها می‌خواستند؛ گیمزرادار نوشته این درخواست قدیمی است.</p>
<p>خود استودیو اوایل تابستان نوشته تبدیل یک جهان‌باز پایدار با چند نقشه — که سرور حرف آخر را می‌زند — به تجربهٔ روان لوکال کار کوچکی نیست. <a href="https://duneawakening.com/news/making-the-single-player-experience-in-dune-awakening/" rel="noopener noreferrer" target="_blank">پست فنی Funcom</a> می‌گوید باید ویژگی‌های چندنفره را ترجمه کنند، مبارزه و برداشت منابع را بالانس کنند، و سنگینی کار را روی دستگاه خودت بیندازند.</p>

<h2>پس این بازی چیست؟</h2>
<p>هنوز <strong>Dune: Awakening</strong> است: بقا، ماسه، Arrakis. گیمزرادار نوشته حالت جدید کنار عرضهٔ کنسول می‌آید. ما از این صفحه روز تقویم نمی‌سازیم.</p>
<p>خلاصه: تک‌نفره می‌شه، ولی The Last of Us نمی‌شه.</p>
<p>Coremega فروشنده نیست. اگه اکانت قانونی پلی‌استیشن می‌خوای، اول ببین آفر همان بازی است، بعد ظرفیت. جدول همان روز را ببین؛ اسکرین قدیمی نبند.</p>
<ul>
<li><a href="/game/ps-dune-awakening">جدول قیمت اکانت قانونی Dune: Awakening</a></li>
<li><a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a></li>
</ul>
{_cta('ps-dune-awakening', 'مقایسه قیمت اکانت Dune: Awakening')}
</section>

{_faq_html([
    (
        'حالت تک‌نفره Dune: Awakening مثل The Last of Us است؟',
        'نه. Bylos به روایت گیمزرادار گفته اگر دنبال بقای تنها باشی اوکی است؛ اگر Last of Us بخواهی ژانر را قاطی کرده‌ای.',
    ),
    (
        'کی روی کنسول می‌آید؟',
        'گیمزرادار نوشته همراه عرضهٔ کنسول، اواخر همین ماه. روز دقیق را از این مصاحبه درنمی‌آوریم.',
    ),
    (
        'این خبر لیک است؟',
        'نه. منبع مصاحبهٔ Joel Bylos با گیمزرادار در Gamescom است، به‌علاوه پست فنی خود Funcom.',
    ),
    (
        'قیمت اکانت قانونی چقدر است؟',
        'عدد تومان ثابت اینجا نمی‌نویسیم. همان روز از جدول مقایسه قیمت Dune: Awakening ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': FC27_EARLY_ACCESS_SLUG,
        'title': 'FC 27 early access 18 September and ratings vote until 10 September',
        'title_fa': 'فیفا ۲۷ ارلی‌اکسس ۱۸ سپتامبر؛ رای امتیاز تا ۱۰',
        'excerpt_fa': (
            'EA تاریخ زده: ارلی‌اکسس Ultimate از ۱۸ سپتامبر، لانچ ۲۵ سپتامبر. '
            'رای Destined for Glory تا ۱۰ سپتامبر باز است. تاریخ وب‌اپ را حدس نمی‌زنیم.'
        ),
        'cover_image': '/blog-media/fc27-early-access-cover.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': f"""
<section class="blog-story" aria-label="ارلی‌اکسس و امتیاز فیفا ۲۷">
<p class="blog-story-kicker">خبر · فیفا ۲۷ · FC 27 · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">اگه <strong>فیفا ۲۷</strong> را برای Ultimate Team می‌خوای، تقویم همین دو هفته است. <a href="https://www.ea.com/games/ea-sports-fc/fc-27/news/fc-27-editions-and-release-dates" rel="noopener noreferrer" target="_blank">صفحهٔ ادیشن EA</a> نوشته ارلی‌اکسس <strong>Ultimate</strong> و <strong>Ultimate Plus</strong> از <strong>۱۸ سپتامبر</strong> شروع می‌شود. لانچ جهانی <strong>۲۵ سپتامبر ۲۰۲۶</strong> است.</p>

<p class="blog-story-punch"><strong>این تاریخ رسمی EA است، نه لیک. عدد تومان نمی‌سازیم. تاریخ وب‌اپ را هم از این صفحه درنمی‌آریم.</strong></p>

{_story_frame(
    src='/blog-media/fc27-early-access-cover.webp',
    alt='ورزشگاه شب؛ توپ روی نقطهٔ وسط زمین زیر نورافکن',
    caption='تصویر توضیحی است، کاور رسمی EA نیست.',
)}

<h2>این هفته چی می‌رسه؟</h2>
<p><a href="https://www.ea.com/games/ea-sports-fc/fc-27/news/pitch-notes-fc27-ratings-deep-dive" rel="noopener noreferrer" target="_blank">Pitch Notes امتیاز</a> نوشته رای کمپین <strong>Destined for Glory</strong> از ۲۱ اوت تا <strong>۱۰ سپتامبر ساعت ۸ صبح به وقت پسیفیک</strong> باز است. خود کمپین از ۲۵ سپتامبر تا ۹ اکتبر روی Ultimate Team می‌آید.</p>
<p>آپدیت نهایی دیتابیس امتیاز با PlayStyles را EA برای «سپتامبر» گفته؛ روز دقیق را از این مطلب نمی‌سازیم.</p>

{_story_frame(
    src='/blog-media/fc27-calendar.webp',
    alt='سه قدم تقویم: پایان رای ۱۰ سپتامبر، ارلی‌اکسس ۱۸ سپتامبر، لانچ ۲۵ سپتامبر',
    caption='۱۰ سپتامبر پایان رای. ۱۸ سپتامبر ارلی‌اکسس. ۲۵ سپتامبر لانچ. منبع: EA.',
)}

<p class="blog-story-punch"><strong>چی قطعیه: ۱۸ سپتامبر ارلی‌اکسس Ultimate و Ultimate Plus، ۲۵ سپتامبر لانچ، پایان رای ۱۰ سپتامبر. چی شایعه است: ساعت ورود وب‌اپ، یا اینکه استاندارد هم ارلی‌اکسس دارد.</strong></p>

<h2>استاندارد ارلی‌اکسس ندارد</h2>
<p>EA سه ادیشن گذاشته: استاندارد، Ultimate، Ultimate Plus. ارلی‌اکسس تا هفت روز فقط روی دو تای آخر است. استاندارد از ۲۵ سپتامبر بازی می‌شود.</p>
<p>از ۱۸ سپتامبر، اعضای <strong>EA Play</strong> تریال ۱۰ ساعته دارند. این را EA در خبر معرفی نوشته. Pro جداست؛ جزئیات اشتراک را از خود EA بخوان، اینجا پلن نمی‌سازیم.</p>

{_story_frame(
    src='/blog-media/fc27-editions-early.webp',
    alt='سه کارت ادیشن: استاندارد بدون ارلی‌اکسس، Ultimate و Ultimate Plus از ۱۸ سپتامبر',
    caption='استاندارد ارلی‌اکسس ندارد. Ultimate و Ultimate Plus از ۱۸ سپتامبر. از صفحهٔ ادیشن EA.',
)}

<h2>برای خرید اکانت یعنی چی؟</h2>
<p>اگه ارلی‌اکسس می‌خوای، اسم ادیشن آفر باید Ultimate یا Ultimate Plus باشد. «فیفا ۲۷» خالی کافی نیست. از ۱۸ سپتامبر می‌شه زد تو بازی — فقط با همین دو ادیشن. ظرفیت Ultimate Team معمولاً ۲ یا ۳ است؛ ظرفیت ۱ فقط آفلاین است.</p>
<p>پنجرهٔ Ultimate Plus تا ۳۱ اوت بود. الان آن پنجره گذشته؛ موجودی فروشگاه را همان روز در جدول ببین.</p>
<ul>
<li><a href="/game/ps-ea-fc-27">جدول قیمت اکانت قانونی فیفا ۲۷</a></li>
<li><a href="/guides/fc-27">راهنمای فیفا ۲۷ — ظرفیت و ادیشن</a></li>
<li><a href="/blog/{FC27_LITE_SLUG}">فیفا ۲۷ Lite رایگان روز لانچ</a></li>
<li><a href="/blog/gheymat-account-fc-27">راهنمای خرید اکانت FC 27</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a></li>
</ul>
{_cta('ps-ea-fc-27', 'مقایسه قیمت اکانت FC 27')}
</section>

{_faq_html([
    (
        'ارلی‌اکسس فیفا ۲۷ کی است؟',
        'به گفته EA از ۱۸ سپتامبر برای Ultimate و Ultimate Plus، تا هفت روز. لانچ همه ادیشن‌ها ۲۵ سپتامبر است.',
    ),
    (
        'استاندارد هم زودتر باز می‌شود؟',
        'نه. صفحهٔ ادیشن EA ارلی‌اکسس را برای Ultimate و Ultimate Plus نوشته. استاندارد از لانچ جهانی است.',
    ),
    (
        'رای امتیاز تا کی است؟',
        'Pitch Notes نوشته رای Destined for Glory تا ۱۰ سپتامبر ساعت ۸ صبح به وقت پسیفیک باز است. خود کمپین از ۲۵ سپتامبر تا ۹ اکتبر است.',
    ),
    (
        'وب‌اپ کی می‌آید؟',
        'EA تاریخ وب‌اپ را در این صفحات نزده. حدس ۱۶ یا ۱۷ سپتامبر را مبنای خرید نگذار.',
    ),
    (
        'قیمت اکانت قانونی فیفا ۲۷ چقدر است؟',
        'عدد تومان ثابت اینجا نمی‌نویسیم. ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین. کورمگا فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': FC27_LITE_SLUG,
        'title': 'FC 27 Lite is free on launch day, not the full game',
        'title_fa': 'فیفا ۲۷ Lite رایگانه؛ Kick-Off است نه کل بازی',
        'excerpt_fa': (
            'EA نسخهٔ رایگان FC 27 Lite را روز لانچ ۲۵ سپتامبر ساعت ۱۶ UTC می‌آورد. '
            'Kick-Off هست؛ بازی کامل نیست. هر وقت خواستی می‌شه ارتقا داد.'
        ),
        'cover_image': '/blog-media/fc27-lite-cover.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': f"""
<section class="blog-story" aria-label="نسخه رایگان FC 27 Lite">
<p class="blog-story-kicker">خبر · فیفا ۲۷ · FC 27 · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">اگه منتظری <strong>فیفا ۲۷</strong> را عجله بخری، EA یک راه وسط گذاشته. <strong>FC 27 Lite</strong> دانلود رایگان است؛ پیش‌نمایش محدود، روز لانچ. <a href="https://www.ea.com/games/ea-sports-fc/fc-27/news/fc-27-editions-and-release-dates" rel="noopener noreferrer" target="_blank">صفحهٔ ادیشن EA</a> نوشته چند مود انتخابی را می‌شه زد؛ مثالش <strong>Kick-Off</strong> است. هر وقت خواستی می‌شه به بازی کامل ارتقا داد.</p>

<p class="blog-story-punch"><strong>چی قطعیه: رایگان، روز لانچ، Kick-Off، ارتقا. چی شایعه است: FUT داخل Lite، انتقال سیو، یا اینکه همهٔ مودها باز است.</strong></p>

<h2>چی توش است؟</h2>
<p>Lite بازی کامل نیست. EA فقط Kick-Off را اسم برده. Career، Ultimate Team و The Grounds را از این جمله درنمیاد. سقف ساعت هم نزده؛ فقط گفته پیش‌نمایش است و ارتقا هر وقت ممکن است.</p>

<h2>کی می‌آد؟</h2>
<p>۲۵ سپتامبر ۲۰۲۶، ساعت ۱۶ UTC — حدود ۱۹:۳۰ به وقت ایران. پلتفرم‌هایی که EA برای Lite نوشته: PlayStation 4، PlayStation 5، Xbox One، Xbox Series X|S، EA App، Steam و Epic Games Store. Nintendo Switch و Switch 2 تو همان لیست Lite نیستند؛ نسخهٔ پولی‌شان جداست.</p>
<p>ارلی‌اکسس ۱۸ سپتامبر مال Ultimate و Ultimate Plus است. Lite از آن تاریخ باز نمی‌شود.</p>

<p class="blog-story-punch"><strong>Lite از ۱۸ سپتامبر باز نمی‌شود. آن تاریخ مال ادیشن پولی Ultimate است، نه دانلود رایگان.</strong></p>

<h2>با تریال EA Play قاطی نکن</h2>
<p>از ۱۸ سپتامبر، EA Play تریال ۱۰ ساعتهٔ بازی کامل دارد. Lite برعکس است: پول نمی‌خواهی، محتوا کم است. اگه Career یا FUT را می‌خواهی تست کنی، تریال به کارت می‌آید. اگه فقط یک Kick-Off می‌خواهی ببینی بازی چطور است، Lite همان روز لانچ کافی است.</p>

<h2>برای خرید یعنی چی؟</h2>
<p>اگه Ultimate Team می‌خواهی و ۱۸ سپتامبر باید تو بازی باشی، Lite کمکت نمی‌کند؛ ادیشن آفر باید Ultimate یا Ultimate Plus باشد. اگه هنوز شک داری استاندارد بگیری، ۲۵ سپتامبر Lite را بزن، بعد تصمیم بگیر. اسم ادیشن را با آفر فروشگاه یکی کن.</p>
<ul>
<li><a href="/game/ps-ea-fc-27">جدول قیمت اکانت قانونی فیفا ۲۷</a></li>
<li><a href="/guides/fc-27">راهنمای فیفا ۲۷ — ظرفیت و ادیشن</a></li>
<li><a href="/blog/{FC27_EARLY_ACCESS_SLUG}">ارلی‌اکسس ۱۸ سپتامبر</a></li>
<li><a href="/blog/gheymat-account-fc-27">راهنمای خرید اکانت FC 27</a></li>
</ul>
{_cta('ps-ea-fc-27', 'مقایسه قیمت اکانت FC 27')}
</section>

{_faq_html([
    (
        'فیفا ۲۷ رایگان می‌شود؟',
        'آره؛ Lite رایگان دانلود می‌شود. بازی کامل نیست.',
    ),
    (
        'Lite همان استاندارد است؟',
        'خیر؛ EA گفته پیش‌نمایش محدود است. مثال مودش Kick-Off است.',
    ),
    (
        'تو Lite می‌شه Ultimate Team زد؟',
        'خیر؛ EA برای Lite حالت Ultimate Team ننوشته. فقط Kick-Off را مثال زده.',
    ),
    (
        'از ۱۸ سپتامبر Lite باز می‌شود؟',
        'خیر؛ EA نوشته ۲۵ سپتامبر ساعت ۱۶ UTC. ارلی‌اکسس مال Ultimate و Ultimate Plus است.',
    ),
    (
        'روی Switch هم Lite هست؟',
        'خیر؛ لیست EA برای Lite پلی‌استیشن، Xbox و فروشگاه‌های PC است. Switch آن‌جا نیست.',
    ),
    (
        'قیمت اکانت قانونی فیفا ۲۷ چقدر است؟',
        'ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-fc-27',
        'title': 'EA Sports FC 27 legal account price guide',
        'title_fa': 'فیفا ۲۷ (FC 27) — قیمت اکانت قانونی، ظرفیت و ادیشن',
        'excerpt_fa': (
            'فیفا ۲۷ همان FC 27 و FIFA 27 است. قبل از خرید اکانت قانونی ببین '
            'Ultimate Team می‌خوای یا نه، کدام ظرفیت و ادیشن به دردت می‌خوره، بعد قیمت فروشگاه‌ها را مقایسه کن.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-ea-fc-27-v2.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': f"""
<p class="blog-lead">سرچ «<strong>فیفا ۲۷</strong>»، «<strong>FC 27</strong>» یا «<strong>FIFA 27</strong>» معمولاً یعنی فصل جدید فوتبال آمده و می‌خوای بدون سردرگمی بخری. فیفا و FC 27 یکی هستند — ارزان‌ترین عدد اگر ظرفیت یا ادیشن اشتباه باشد، خرید بدی است. اول سبک بازی‌ات را مشخص کن. نقطهٔ شروع قیمت: <a href="/game/ps-ea-fc-27">جدول اکانت قانونی FC 27</a>؛ جزئیات ظرفیت: <a href="/guides/fc-27">راهنمای فیفا ۲۷</a>.</p>

<h2>الان کجای تقویمیم؟</h2>
<p>عرضه جهانی <strong>۲۵ سپتامبر ۲۰۲۶</strong> است. Ultimate و Ultimate Plus از <strong>۱۸ سپتامبر</strong> ارلی‌اکسس می‌دهند. تا <strong>۳۱ اوت</strong> پیش‌خرید همین دو ادیشن، یک پک ICON بین‌المللی ۸۵+ غیرقابل‌فروش برای Ultimate Team هم می‌دهد.</p>
<p>۱۷ اوت EA ریتینگ تاپ ۲۷ را گذاشت: کیلیان امباپه، ارلینگ هالند و آلکسیا پوتياس هر سه <strong>۹۱</strong>. ۲۴ اوت کلاس ICON سال ۲۷ آمد؛ اسم‌های درشتش سرخیو آگوئرو، رافائل واران، پپه و کریستین سینکلر است. لوسیو و یایا توره هم از Hero رفتن بالا ICON شدن. عدد ریتینگ نزدیک لانچ با آپدیت اسکواد عوض می‌شود — اسکرین امروز را تا ابد نبند. تقویم نزدیک لانچ: <a href="/blog/{FC27_EARLY_ACCESS_SLUG}">ارلی‌اکسس ۱۸ سپتامبر و رای امتیاز</a>. نسخهٔ رایگان روز لانچ: <a href="/blog/{FC27_LITE_SLUG}">FC 27 Lite</a>.</p>

<h2>اکانت قانونی یعنی چه؟</h2>
<p>یعنی فروشگاه واقعی، ظرفیت مشخص و خرید در همان صفحهٔ محصول فروشگاه — نه وعدهٔ مبهم در چت. توضیح کامل: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>FC 27 بیشتر آنلاین است یا آفلاین؟</h2>
<p>EA Sports FC هم کمپین/کیک‌آف دارد هم <strong>Ultimate Team</strong> و آنلاین رقابتی. اگر UT، Division Rivals یا کوآپ آنلاین بازی می‌کنی، اکانت باید برای آنلاین مناسب باشد. اگر فقط گهگاه آفلاین با دوست محلی بازی می‌کنی، ظرفیت ارزان‌تر گاهی کافی است — ولی برای فصل فوتبال معمولاً آنلاین مهم است.</p>

<h2>ادیشن‌ها را قاطی نکن</h2>
<p>استاندارد، Ultimate و Ultimate Plus محتویات و قیمت یکسانی ندارند. بعضی ادیشن‌ها امتیاز UT، آیتم پیش‌سفارش یا دسترسی زودتر می‌دهند. قبل از پرداخت، <strong>اسم دقیق ادیشن</strong> داخل عنوان آفر فروشگاه را بخوان؛ «FC 27» به‌تنهایی کافی نیست.</p>

<h2>کدام ظرفیت برای FC 27؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> فقط آفلاین — اگر Ultimate Team و آنلاین برایت مهم نیست.</li>
<li><strong>ظرفیت ۲:</strong> آنلاین و آفلاین — پیشنهاد بیشتر گیمرهای UT و بازی با دوست.</li>
<li><strong>ظرفیت ۳:</strong> فقط آنلاین — اغلب اقتصادی‌تر اگر اینترنت پایدار داری و آفلاین نمی‌خواهی.</li>
</ul>
<p>جزئیات: <a href="/guides/ps-account-capacities">راهنمای ظرفیت ۱، ۲ و ۳</a>.</p>

<h2>مقایسه قیمت همین الان</h2>
<p>Coremega فروشنده نیست؛ قیمت و موجودی فروشگاه‌های واقعی را کنار هم می‌چیند. در صفحهٔ بازی ظرفیت را فیلتر کن، جدول را ببین و با «مشاهده در فروشگاه» خرید را آنجا تمام کن. نزدیک رویداد یا آپدیت بزرگ، قیمت و موجودی سریع عوض می‌شود — به اسکرین قدیمی اعتماد نکن.</p>
{_cta('ps-ea-fc-27', 'مقایسه قیمت اکانت FC 27')}

<h2>اشتباهات رایج خرید FC 27</h2>
<ul>
<li>خرید ظرفیت ۱ فقط به‌خاطر قیمت، در حالی که فقط Ultimate Team می‌خوای</li>
<li>ندیدن فرق ادیشن استاندارد و Ultimate</li>
<li>پرداخت قبل از چک موجودی و شرایط فعال‌سازی همان فروشگاه</li>
<li>مقایسه نکردن چند فروشگاه در یک روز</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>ادیشن دقیقاً همان باشد که می‌خواهی.</li>
<li>ظرفیت در عنوان/توضیح آفر مشخص باشد.</li>
<li>قیمت چند فروشگاه را همان روز ببین.</li>
<li>شرایط فروشگاه را قبل از پرداخت بخوان.</li>
<li>اگر چیزی مبهم بود، از فروشگاه بپرس.</li>
</ol>
<p>چک‌لیست عمومی‌تر: <a href="/blog/checklist-kharid-account-ghanooni">چک‌لیست خرید اکانت قانونی</a>.</p>

{_faq_html([
    (
        'برای Ultimate Team کدام ظرفیت بهتر است؟',
        'معمولاً ظرفیت ۲ یا ۳. ظرفیت ۱ فقط آفلاین است و برای UT مناسب نیست.',
    ),
    (
        'قیمت FC 27 چرا هر روز عوض می‌شود؟',
        'به فروشگاه، موجودی، ادیشن و زمان رویداد بستگی دارد؛ همان روز از جدول مقایسه ببین.',
    ),
    (
        'Coremega FC 27 می‌فروشد؟',
        'خیر. فقط مقایسه قیمت است؛ خرید در سایت فروشگاه انجام می‌شود.',
    ),
    (
        'استاندارد بگیرم یا Ultimate؟',
        'اگر ارلی‌اکسس، امتیاز UT یا پک ICON پیش‌خرید برایت مهم است Ultimate یا Ultimate Plus را چک کن؛ وگرنه استاندارد معمولاً کافی است — اسم ادیشن آفر را بخوان.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-black-ops-7',
        'title': 'Call of Duty Black Ops 7 legal account guide',
        'title_fa': 'قیمت اکانت قانونی Black Ops 7 — مولتی‌پلیر، ادیشن و ظرفیت',
        'excerpt_fa': (
            'برای خرید اکانت قانونی Call of Duty: Black Ops 7 اول ببین کمپین می‌خوای یا '
            'مولتی/وارزون، بعد ظرفیت و ادیشن را انتخاب کن و قیمت فروشگاه‌ها را مقایسه کن.'
        ),
        'cover_image': (
            'https://api-production-1eef8.up.railway.app/media/covers/'
            'ps-call-of-duty-black-ops-7-c28c2c27a9.webp'
        ),
        'game_ids': ['ps-call-of-duty-black-ops-7'],
        'body_fa': f"""
<p class="blog-lead">اگر دنبال «<strong>قیمت اکانت Black Ops 7</strong>» هستی، احتمالاً بین کمپین، مولتی‌پلیر و فصل‌های آنلاین مرددی. در COD ارزان‌ترین آفر وقتی ظرفیت آنلاین درست نباشد، عملاً به درد نمی‌خورد.</p>

<h2>اکانت قانونی یعنی چه؟</h2>
<p>مسیر شفاف از فروشگاه واقعی با ظرفیت مشخص — نه اکانت مبهم. بیشتر بخوان: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>Black Ops 7 چطور بازی می‌شود؟</h2>
<p>این سری معمولاً <strong>کمپین</strong> دارد، ولی قلب تجربه برای خیلی‌ها <strong>مولتی‌پلیر، رنک و محتوای فصلی</strong> است. اگر آنلاین بازی می‌کنی، اکانت باید برای آنلاین مناسب باشد. نسخه‌های اشتباه (مثلاً Cold War یا عنوان قدیمی‌تر) را با Black Ops 7 قاطی نکن — اسم کامل بازی را در آفر چک کن.</p>

<h2>سیزن ۵ Reloaded همین حالا زنده است</h2>
<p>۲۰ اوت آپدیت میانی سیزن آمد. نقشه زامبی <strong>Rex Infernus</strong> آخرین نقشهٔ موجی Black Ops 7 است و قوس Dark Aether را می‌بندد. مولتی هم نقشه پین‌بال <strong>Turbo Tilt</strong> گرفت.</p>
<p>Modern Warfare 4 قرار است ۲۳ اکتبر بدون زامبی بیاید؛ یعنی این آخرین محتوای زامبی موجی برای مدتی است. کارت کالینگ اضافه اگر کوئست اصلی را قبل از Directed Mode تمام کنی بعدش برنمی‌گردد — تاریخ Directed Mode هنوز اعلام نشده. نزدیک سیزن و باندل، قیمت فروشگاه‌ها سریع عوض می‌شود.</p>

<h2>ادیشن و باندل</h2>
<p>استاندارد، Vault/پاس فصل و باندل‌های ویژه قیمت و محتوای متفاوت دارند. بعضی فقط اسکین و XP دارند؛ بعضی دسترسی زودتر. قبل از پرداخت عنوان دقیق ادیشن را با چیزی که می‌خواهی مقایسه کن.</p>

<h2>کدام ظرفیت؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> فقط آفلاین — بیشتر برای کمپین Alone.</li>
<li><strong>ظرفیت ۲:</strong> آنلاین و آفلاین — انتخاب امن برای بیشتر گیمرهای COD.</li>
<li><strong>ظرفیت ۳:</strong> فقط آنلاین — اگر تقریباً همیشه مولتی می‌روی و اینترنت پایدار داری.</li>
</ul>
<p>راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>

<h2>مقایسه قیمت</h2>
<p>قیمت نزدیک سیزن، باندل و تخفیف فروشگاه‌ها جابه‌جا می‌شود. همان روز جدول را ببین؛ به عدد اسکرین‌شات هفتهٔ پیش اعتماد نکن.</p>
{_cta('ps-call-of-duty-black-ops-7', 'مقایسه قیمت اکانت Black Ops 7')}

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید عنوان قدیمی‌تر COD به‌جای Black Ops 7</li>
<li>گرفتن ظرفیت ۱ در حالی که فقط رنکد مولتی می‌خواهی</li>
<li>ندیدن فرق باندل و نسخهٔ استاندارد</li>
<li>پرداخت بدون خواندن شرایط فعال‌سازی فروشگاه</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>اسم بازی دقیقاً Black Ops 7 باشد.</li>
<li>ادیشن و ظرفیت مشخص باشد.</li>
<li>چند فروشگاه را همان روز مقایسه کن.</li>
<li>موجودی و شرایط فروشگاه را بخوان.</li>
</ol>

{_faq_html([
    (
        'برای مولتی‌پلیر ظرفیت ۱ کافی است؟',
        'خیر. ظرفیت ۱ فقط آفلاین است؛ برای مولتی معمولاً ۲ یا ۳ لازم است.',
    ),
    (
        'با WZ یا فصل رایگان چه فرقی دارد؟',
        'آفر کامل بازی با محتوای محدود/رایگان یکی نیست. عنوان و ادیشن آفر را دقیق بخوان.',
    ),
    (
        'چرا قیمت‌ها فرق زیاد دارند؟',
        'ادیشن، ظرفیت، موجودی و زمان تخفیف فروشگاه‌ها فرق می‌کند — جدول همان روز مرجع بهتری است.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-battlefield-6',
        'title': 'Battlefield 6 legal account buying guide',
        'title_fa': 'جمعه شب Battlefield 6؛ وقتی اسکاد منتظر توست',
        'excerpt_fa': (
            'یک پیام در گروه، یک اسکرین قیمت، و نقشه‌ای که بدون تو شروع می‌شود. '
            'قبل از خرید اکانت قانونی Battlefield 6 ببین برای اسکاد آمده‌ای یا نه.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-battlefield-6-v2.jpg',
        'game_ids': ['ps-battlefield-6'],
        'body_fa': f"""
<section class="blog-story" aria-label="داستان خرید Battlefield 6">
<p class="blog-story-kicker">جمعه شب · اسکاد · Battlefield 6</p>
<p class="blog-lead">ساعت نزدیک دوازده است. در گروه صوتی کسی می‌گوید «داره لود می‌کنه» و تو هنوز روی یک اسکرین قیمت گیر کرده‌ای. Battlefield 6 برای بیشتر آدم‌ها یعنی همین لحظه: نقشهٔ شلوغ، اسکاد، دود و دویدن. اگر اکانتت برای آنلاین ساخته نشده باشد، داستان همین‌جا تمام می‌شود — بقیه بازی می‌کنند و تو تماشاچی می‌مانی.</p>

<blockquote class="blog-story-pull">
<p>«بیا دیگه.» سه کلمه. همان سه کلمه‌ای که اگر ظرفیت اشتباه خریده باشی، جوابی برایش نداری.</p>
</blockquote>

{_story_frame(
    src='/covers/ps-battlefield-6-v2.jpg',
    alt='Battlefield 6 — میدان شلوغ و اسکاد',
    caption='نقشه پر است. جای خالی در اسکاد یعنی کسی جا مانده — معمولاً کسی که عجله کرده و فقط ارزان‌ترین عدد را دیده.',
)}

<h2>خود بازی چه داستانی دارد</h2>
<p>Battlefield 6 فقط اسکاد جمعه شب نیست. یک کمپین تک‌نفره هم دارد — فیلم جنگی کوتاهی که همان دنیا را می‌سازد. پایان و پیچش‌ها را اینجا نمی‌نویسم؛ فقط همان چیزی که قبل از ورود به نقشه باید بدانی.</p>
<p>سال ۲۰۲۷ است. ناتو ترک برمی‌دارد. چند کشور اروپایی کنار می‌کشند و اتحادی هفتادساله شبیه ساختمانی می‌شود که ستون‌هایش را یکی‌یکی برداشته‌اند. در این خلأ، ائتلافی از کشورهای متخاصم یک شرکت نظامی خصوصی را جلو می‌اندازد: <strong>Pax Armata</strong>. مزدورانی که وطن نمی‌خرند؛ قرارداد می‌خرند.</p>
<blockquote class="blog-story-pull">
<p>جنگ نیابتی شروع شده. تو هنوز اسم دقیق دشمن را حفظ نکرده‌ای؛ فقط می‌دانی کسی آمده ناتو را از داخل خالی کند.</p>
</blockquote>
{_story_beats([
    (
        '۲۰۲۷',
        'ناتو در حال فروریزی',
        'پایگاه‌ها، نشست‌ها، خیابان‌های شهری. اگر ستون‌ها فرو بریزند، جنگ دیگر «آن‌طرف مرز» نیست — به کوچه و پل و مترو می‌رسد.',
    ),
    (
        'دشمن',
        'Pax Armata',
        'ارتش قراردادی با دسترسی جهانی. کسی که روبه‌رویت می‌ایستد لزوماً پرچم یک کشور را روی شانه ندارد؛ قرارداد دارد و بی‌رحم است.',
    ),
    (
        'تو',
        'Dagger 1-3',
        'یگان Marine Raiders آمریکا. در کمپین جای اعضای همین اسکاد را می‌گیری: ساحل جبل‌الطارق، کوچه‌های بروکلین، زره در بیابان.',
    ),
])}
<p>کمپین مأموریت‌های به‌هم‌پیوسته است؛ مولتی‌پلیر همان جنگ بدون تیتراژ. اگر برای داستان آمده‌ای، کمپین را تمام کن. اگر برای «بیا دیگه» آمده‌ای، باید آنلاین باشی — وگرنه فیلم را تنهایی دیده‌ای و اسکاد بدون تو نقشه را گرفته.</p>

<h2>آپدیت Top Gun و تریال</h2>
<p>۱۸ اوت آپدیت 1.4.2.0 آمد: نقشه <strong>Wake Island</strong> برگشت، حالت Carrier Strike و دو جت دونفره. تریال رایگان از ۱۸ تا ۲۵ اوت بود. اگه از دست دادی، مسیر خرید همان <a href="/game/ps-battlefield-6">جدول قیمت</a> است — نه لینک مبهم تریال تمام‌شده.</p>
<p>مود تازه بتل‌رویال <strong>Rapid Royale</strong> با فصل پنج می‌آد، نه از ۱۵ سپتامبر. جزئیات: <a href="/blog/خبر-مود-تازه-battlefield-6-شبیه-بتلرویال-سریع-وارزون-است">مود سریع Redsec</a>.</p>

<h2>دو راه، یک جمعه</h2>
<p>این بازی کمپین تنهایی هم دارد، ولی چیزی که دوستان برایش بیدار می‌مانند آنلاین است. قبل از اینکه به <a href="/guides/legal-ps-accounts">اکانت قانونی</a> و جدول قیمت برسی، یک انتخاب ساده است:</p>
{_story_split(
    'ظرفیت ۱ — تماشا از لابی',
    'آفلاین. اگر اینترنت قطع است یا فقط داستان می‌خواهی، شاید کافی باشد. برای اسکاد جمعه شب معمولاً یعنی جا ماندن.',
    'ظرفیت ۲ یا ۳ — داخل نقشه',
    'آنلاین. ظرفیت ۲ انعطاف آفلاین هم می‌دهد؛ ظرفیت ۳ اگر مطمئنی همیشه به نت وصلی، اغلب ارزان‌تر است. جزئیات: راهنمای ظرفیت‌ها.',
)}
<p>فرق دقیق ۱ و ۲ و ۳ را در <a href="/guides/ps-account-capacities">راهنمای ظرفیت</a> بخوان؛ اینجا فقط این را بدان که Battlefield بدون آنلاین، همان بازی‌ای نیست که دوستانت ازش حرف می‌زنند.</p>

<h2>ادیشن را قاطی نکن</h2>
<p>روی جعبه همه «Battlefield 6» نوشته‌اند. داخل آفر فروشگاه ممکن است استاندارد باشد یا بسته‌ای با اسکین و بوست. اگر دنبال همان نسخه‌ای هستی که اسکاد بازی می‌کند، اسم دقیق ادیشن را بخوان — نه فقط پوستر.</p>

{_cta('ps-battlefield-6', 'قیمت امشب Battlefield 6 را مقایسه کن')}

<h2>اشتباهات رایج این جمعه</h2>
<ul>
<li>خرید ظرفیت ۱ فقط چون عددش کوچک‌تر است، بعد پیام «نیای؟» را بی‌جواب گذاشتن</li>
<li>خرید Battlefield قدیمی به‌جای ۶</li>
<li>اعتماد به اسکرین قیمت دیروز؛ موجودی و عدد نزدیک سیزن عوض می‌شود</li>
</ul>
<p>Coremega فروشنده نیست. جدول را همان شب ببین، ظرفیت را فیلتر کن، بعد با «مشاهده در فروشگاه» خرید را همان‌جا تمام کن.</p>
</section>

{_faq_html([
    (
        'داستان کمپین را اینجا اسپویل می‌کنید؟',
        'نه. فقط زمینهٔ جنگ ناتو و Pax Armata و اسکاد Dagger 1-3. پایان و پیچش‌ها مال خودت است.',
    ),
    (
        'بدون اینترنت می‌شود Battlefield 6 بازی کرد؟',
        'کمپین ممکن است باشد، ولی تجربهٔ اصلی اسکاد و نقشهٔ شلوغ آنلاین است. اگر نت نداری، قبل از پرداخت دوباره فکر کن.',
    ),
    (
        'برای اسکاد ظرفیت ۳ کافی است؟',
        'اگر همیشه آنلاین می‌روی و اینترنت پایدار داری، معمولاً بله. اگر گاهی آفلاین هم می‌خواهی، ظرفیت ۲ امن‌تر است.',
    ),
    (
        'Coremega اکانت می‌فروشد؟',
        'خیر؛ قیمت فروشگاه‌های واقعی را کنار هم می‌گذارد. خرید در سایت همان فروشگاه انجام می‌شود.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-ghost-of-yotei',
        'title': 'Ghost of Yotei legal account guide',
        'title_fa': 'خرید اکانت قانونی Ghost of Yotei — ظرفیت و قیمت',
        'excerpt_fa': (
            'Ghost of Yōtei بیشتر تجربهٔ تک‌نفره و اتمسفریک است. ببین آفلاین می‌خوای یا '
            'آنلاین، کدام ظرفیت مناسب است، بعد قیمت اکانت قانونی را مقایسه کن.'
        ),
        'cover_image': (
            'https://api-production-1eef8.up.railway.app/media/covers/'
            'ps-ghost-of-yotei-0b66c74dec.webp'
        ),
        'game_ids': ['ps-ghost-of-yotei'],
        'body_fa': f"""
<p class="blog-lead">اگر دنبال «<strong>خرید اکانت Ghost of Yotei</strong>» هستی، احتمالاً بیشتر برای داستان و گشت‌وگذار در دنیا آمده‌ای تا رنکد آنلاین. این فرق مهم است؛ چون ظرفیت مناسب شوتر آنلاین با اکشن‌ادونچر تک‌نفره یکی نیست.</p>

<h2>اکانت قانونی</h2>
<p>مسیر شفاف خرید از فروشگاه واقعی. توضیح: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>سبک بازی را با ظرفیت هماهنگ کن</h2>
<p>اگر عمدتاً کمپین و آفلاین می‌روی، ظرفیت ۱ می‌تواند منطقی باشد. اگر ویژگی آنلاین، کوآپ یا آپدیت‌هایی داری که به اینترنت نیاز دارند، ظرفیت ۲ انعطاف بیشتری می‌دهد. جزئیات را در آفر فروشگاه و <a href="/guides/ps-account-capacities">راهنمای ظرفیت</a> ببین.</p>

<h2>اکسپنشن اکتبر را با بازی پایه قاطی نکن</h2>
<p>اول اکتبر ۲۰۲۶ بسته <strong>Echoes of Sekigahara</strong> و حالت <strong>Most Wanted</strong> می‌آید — برای مالک بازی ۱۴.۹۹ دلار. Complete Edition هم ۶۹.۹۹ دلار است. همان روز آپدیت رایگان: Beauty of Yotei و ترنسموگ زره. حالت Legends (کوآپ آنلاین) از قبل روی بازی پایه رایگان است؛ اگر کوآپ می‌خواهی ظرفیت آنلاین‌دار بگیر.</p>

<h2>ادیشن و نسخه</h2>
<p>Deluxe/پک‌های ویژه ممکن است آیتم اضافه یا دسترسی متفاوت داشته باشند. قبل از پرداخت اسم ادیشن را با چیزی که می‌خواهی یکی کن.</p>

<h2>مقایسه قیمت</h2>
<p>قیمت نزدیک انتشار یا تخفیف فروشگاهی جابه‌جا می‌شود. عدد ثابت در مطلب تاریخ‌مصرف دارد؛ جدول زنده مرجع بهتری است.</p>
{_cta('ps-ghost-of-yotei', 'مقایسه قیمت اکانت Ghost of Yotei')}

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید ادیشن اشتباه فقط به‌خاطر قیمت پایین‌تر</li>
<li>نادیده گرفتن شرایط فعال‌سازی</li>
<li>مقایسه نکردن چند فروشگاه</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>عنوان و ادیشن درست باشد.</li>
<li>ظرفیت با سبک بازی‌ات جور باشد.</li>
<li>موجودی فروشگاه را چک کن.</li>
<li>قیمت چند فروشگاه را ببین.</li>
</ol>

{_faq_html([
    (
        'برای تجربهٔ داستان ظرفیت ۱ کافی است؟',
        'اگر فقط آفلاین و کمپین می‌خواهی، اغلب بله. اگر به آنلاین هم نیاز داری، ظرفیت ۲ را بررسی کن.',
    ),
    (
        'با Ghost of Tsushima یکی است؟',
        'خیر. عنوان آفر باید Ghost of Yotei / Yōtei باشد؛ بازی قبلی را اشتباه نگیر.',
    ),
    (
        'از کجا قیمت به‌روز ببینم؟',
        'از صفحهٔ مقایسه قیمت Coremega برای همین بازی؛ خرید در فروشگاه انجام می‌شود.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-resident-evil-requiem',
        'title': 'Resident Evil Requiem legal account guide',
        'title_fa': 'خرید اکانت قانونی Resident Evil Requiem — ظرفیت و ادیشن',
        'excerpt_fa': (
            'قبل از خرید اکانت قانونی Resident Evil Requiem، ادیشن و ظرفیت را با سبک '
            'بازی وحشت‌ات هماهنگ کن و قیمت فروشگاه‌ها را یک‌جا مقایسه کن.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-resident-evil-requiem.jpg',
        'game_ids': ['ps-resident-evil-requiem'],
        'body_fa': f"""
<p class="blog-lead">سرچ «<strong>قیمت اکانت Resident Evil Requiem</strong>» معمولاً یعنی می‌خواهی وارد یک تجربهٔ وحشت تک‌نفره شوی — ولی باز هم ادیشن اشتباه یا ظرفیت نامشخص خرید را خراب می‌کند. وسط اوت ۲۰۲۶ بازی دوباره رفت صدر جدول فروش انگلیس؛ جو فروش عوض نمی‌کند که عنوان آفر باید دقیقاً Requiem باشد.</p>

<h2>اکانت قانونی</h2>
<p>فروشگاه واقعی، ظرفیت مشخص، خرید در همان سایت. <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>کمپین وحشت؛ آنلاین چقدر مهم است؟</h2>
<p>عمدهٔ تجربهٔ Resident Evil معمولاً <strong>تک‌نفره</strong> است. اگر فقط استوری می‌خواهی، ظرفیت آفلاین می‌تواند کافی باشد. اگر محتوای اضافهٔ آنلاین یا ویژگی‌هایی وابسته به اینترنت داری، ظرفیت ۲ امن‌تر است. آفر را دقیق بخوان.</p>

<h2>ادیشن Deluxe و بسته‌ها</h2>
<p>Deluxe یا باندل ممکن است آیتم، لباس یا محتوای اضافه داشته باشد. «Requiem» را با قسمت‌های قدیمی سری (۷، Village، ۴ ریمیک و …) قاطی نکن.</p>

<h2>کدام ظرفیت؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> مناسب تجربهٔ آفلاین/داستان.</li>
<li><strong>ظرفیت ۲:</strong> اگر انعطاف آنلاین/آفلاین می‌خواهی.</li>
<li><strong>ظرفیت ۳:</strong> فقط وقتی مطمئنی آنلاین می‌خواهی.</li>
</ul>
<p><a href="/guides/ps-account-capacities">راهنمای ظرفیت ۱، ۲ و ۳</a></p>

<h2>مقایسه قیمت</h2>
{_cta('ps-resident-evil-requiem', 'مقایسه قیمت اکانت Resident Evil Requiem')}

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید قسمت دیگر سری به‌جای Requiem</li>
<li>ندیدن فرق ادیشن استاندارد و Deluxe</li>
<li>پرداخت بدون چک شرایط فروشگاه</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>عنوان دقیقاً Resident Evil Requiem باشد.</li>
<li>ادیشن و ظرفیت مشخص باشد.</li>
<li>چند فروشگاه را مقایسه کن.</li>
<li>موجودی را همان روز چک کن.</li>
</ol>

{_faq_html([
    (
        'برای استوری Alone ظرفیت ۱ خوب است؟',
        'اغلب بله. اگر به ویژگی آنلاین هم نیاز داری، ظرفیت ۲ را ببین.',
    ),
    (
        'Deluxe ارزش دارد؟',
        'بستگی به محتوای اضافه و قیمت اختلاف دارد؛ لیست ادیشن داخل آفر را بخوان و با استاندارد مقایسه کن.',
    ),
    (
        'Coremega اکانت می‌فروشد؟',
        'خیر. فقط قیمت فروشگاه‌ها را کنار هم می‌گذاریم.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-ac-shadows',
        'title': "Assassin's Creed Shadows legal account guide",
        'title_fa': 'خرید اکانت قانونی Assassin’s Creed Shadows — ظرفیت و قیمت',
        'excerpt_fa': (
            'برای خرید اکانت قانونی Assassin’s Creed Shadows اول ادیشن و ظرفیت را '
            'با سبک سندباکس/استوری هماهنگ کن، بعد قیمت فروشگاه‌ها را مقایسه کن.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-ac-shadows.jpg',
        'game_ids': ['ps-ac-shadows'],
        'body_fa': f"""
<p class="blog-lead">اگر «<strong>قیمت اکانت Assassin’s Creed Shadows</strong>» را سرچ کرده‌ای، احتمالاً بین ساعات طولانی جهان‌باز و ادیشن‌های گران مرددی. اول مشخص کن چه نسخه‌ای می‌خواهی، بعد قیمت را مقایسه کن.</p>

<h2>اکانت قانونی</h2>
<p>خرید شفاف از فروشگاه واقعی با ظرفیت معلوم. <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>سبک Shadows و ظرفیت</h2>
<p>این قسمت بیشتر روی <strong>کمپین و گشت‌وگذار</strong> تمرکز دارد. برای Alone آفلاین، ظرفیت ۱ می‌تواند کافی باشد. اگر آنلاین، کوآپ یا خدماتی مثل آپدیت/فیچر شبکه‌ای برایت مهم است، ظرفیت ۲ انتخاب امن‌تری است. <a href="/guides/ps-account-capacities">راهنمای ظرفیت‌ها</a></p>

<h2>ادیشن‌ها (استاندارد، Gold، Ultimate و …)</h2>
<p>ادیشن بالاتر معمولاً پس فصل، آیتم یا محتوای اضافه دارد. اختلاف قیمت را با چیزی که واقعاً استفاده می‌کنی بسنج. عنوان آفر باید <strong>Shadows</strong> باشد نه Valhalla، Odyssey یا <strong>Black Flag Resynced</strong> — آن ریمستر دزدان دریایی است، این ژاپن فئودال.</p>

<h2>مقایسه قیمت</h2>
<p>نزدیک تخفیف‌های فروشگاهی قیمت‌ها جابه‌جا می‌شود؛ جدول همان روز را ببین.</p>
{_cta('ps-ac-shadows', 'مقایسه قیمت اکانت AC Shadows')}

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید قسمت قدیمی Assassin’s Creed به‌جای Shadows</li>
<li>پرداخت برای Ultimate بدون نیاز به پس فصل</li>
<li>چک نکردن ظرفیت و شرایط فروشگاه</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>عنوان دقیقاً Assassin’s Creed Shadows باشد.</li>
<li>ادیشن با نیازت بخواند.</li>
<li>ظرفیت مشخص باشد.</li>
<li>چند فروشگاه را مقایسه کن.</li>
</ol>

{_faq_html([
    (
        'Gold/Ultimate بخرم؟',
        'فقط اگر محتوای اضافه و پس فصل را واقعاً می‌خواهی. وگرنه استاندارد اغلب کافی است.',
    ),
    (
        'برای استوری ظرفیت ۱ کافی است؟',
        'برای تجربهٔ آفلاین معمولاً بله؛ برای انعطاف بیشتر ظرفیت ۲ را ببین.',
    ),
    (
        'از کجا بخرم؟',
        'قیمت را در Coremega مقایسه کن و خرید را در فروشگاه انتخابی تمام کن.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'gheymat-account-mortal-kombat-1',
        'title': 'Mortal Kombat 1 legal account guide',
        'title_fa': 'خرید اکانت قانونی Mortal Kombat 1 — آنلاین، ادیشن و ظرفیت',
        'excerpt_fa': (
            'Mortal Kombat 1 هم تاور/استوری دارد هم رنکد آنلاین. قبل از خرید اکانت قانونی '
            'ببین آنلاین می‌خوای یا نه، ادیشن را چک کن و قیمت فروشگاه‌ها را مقایسه کن.'
        ),
        'cover_image': (
            'https://api-production-1eef8.up.railway.app/media/covers/'
            'ps-mortal-kombat-1-7df72f05ac.webp'
        ),
        'game_ids': ['ps-mortal-kombat-1'],
        'body_fa': f"""
<p class="blog-lead">سرچ «<strong>قیمت اکانت Mortal Kombat 1</strong>» معمولاً دو گروه دارد: کسی که تاور و استوری می‌خواهد، و کسی که رنکد و کشتی آنلاین می‌رود. ظرفیت و ادیشن برای این دو گروه یکی نیست.</p>

<h2>اکانت قانونی</h2>
<p><a href="/guides/legal-ps-accounts">اکانت قانونی</a> یعنی فروشگاه واقعی و ظرفیت شفاف — نه اکانت مبهم.</p>

<h2>آنلاین در MK1 چقدر مهم است؟</h2>
<p>اگر Kombat League، کشتی با دوست آنلاین یا محتوای فصلی می‌خواهی، ظرفیت آنلاین‌دار بگیر. اگر فقط استوری و تاور آفلاین می‌روی، ظرفیت ۱ ممکن است کافی باشد. Definitive Edition را با نسخهٔ پایه اشتباه نگیر — اگر آفر «Definitive» است، همان را می‌گیری. بازی هنوز روی جدول فروش می‌آید؛ ارزان‌ترین عدد اگر ادیشن قدیمی MK11 باشد، خرید MK1 نیست.</p>

<h2>ادیشن‌ها و کولکشن‌ها</h2>
<p>پایه، Definitive و کولکشن‌هایی مثل Khaos Reigns محتوای متفاوت دارند (فاینترها، اسکین، پس فصل). عنوان دقیق آفر را بخوان.</p>

<h2>کدام ظرفیت؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> استوری/تاور آفلاین.</li>
<li><strong>ظرفیت ۲:</strong> بهترین انتخاب عمومی برای استوری + آنلاین.</li>
<li><strong>ظرفیت ۳:</strong> اگر تقریباً فقط آنلاین می‌جنگی.</li>
</ul>
<p><a href="/guides/ps-account-capacities">راهنمای ظرفیت ۱، ۲ و ۳</a></p>

<h2>مقایسه قیمت</h2>
{_cta('ps-mortal-kombat-1', 'مقایسه قیمت اکانت Mortal Kombat 1')}
<p>اگر دنبال بستهٔ کامل‌تری هستی، صفحهٔ <a href="/game/ps-mk1-definitive">Mortal Kombat 1 Definitive</a> را هم جدا چک کن — همان بازی با ادیشن متفاوت است.</p>

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید MK11 یا عنوان قدیمی به‌جای MK1</li>
<li>گرفتن ظرفیت ۱ برای رنکد آنلاین</li>
<li>ندیدن فرق پایه و Definitive</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>عنوان Mortal Kombat 1 (یا Definitive اگر همان را می‌خواهی) باشد.</li>
<li>ظرفیت با آنلاین/آفلاین جور باشد.</li>
<li>چند فروشگاه را مقایسه کن.</li>
<li>شرایط فروشگاه را بخوان.</li>
</ol>

{_faq_html([
    (
        'برای رنکد کدام ظرفیت؟',
        'معمولاً ۲ یا ۳. ظرفیت ۱ فقط آفلاین است.',
    ),
    (
        'پایه بخرم یا Definitive؟',
        'اگر فاینترها و محتوای اضافه را می‌خواهی Definitive را مقایسه کن؛ وگرنه پایه کافی است.',
    ),
    (
        'Coremega MK می‌فروشد؟',
        'خیر. فقط مقایسه قیمت فروشگاه‌هاست.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'checklist-kharid-account-ghanooni',
        'title': 'Legal account buying checklist',
        'title_fa': 'چک‌لیست خرید اکانت قانونی — قبل از پرداخت این‌ها را ببینید',
        'excerpt_fa': (
            'برای خرید اکانت قانونی پلی‌استیشن یا ایکس‌باکس، اول ظرفیت و فروشگاه را '
            'شفاف کنید؛ بعد قیمت را در Coremega مقایسه کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-spiderman2.jpg',
        'game_ids': [],
        'body_fa': f"""
<p class="blog-lead">سرچ «<strong>اکانت قانونی</strong>» معمولاً یعنی می‌خواهید مسیر خرید شفاف باشد، نه فقط ارزان‌ترین عدد. این چک‌لیست کوتاه همان مسیر را قبل از پرداخت مرور می‌کند.</p>
<h2>۱) اکانت قانونی یعنی چه؟</h2>
<p>یعنی فروشگاه واقعی، ظرفیت مشخص و خرید در همان سایت فروشگاه — نه وعدهٔ مبهم. توضیح کامل: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>
<h2>۲) ظرفیت را با نیازتان هماهنگ کنید</h2>
<p>در پلی‌استیشن معمولاً سه ظرفیت می‌بینید (۱ آفلاین، ۲ آنلاین/آفلاین، ۳ آنلاین). جزئیات: <a href="/guides/ps-account-capacities">راهنمای ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>۳) قیمت را یک‌جا مقایسه کنید</h2>
<p>Coremega فروشنده نیست؛ قیمت و موجودی فروشگاه‌های همگام‌شده را کنار هم می‌چیند. از <a href="/games">کاتالوگ آنلاین</a> بازی را باز کنید، ظرفیت را فیلتر کنید و «مشاهده در فروشگاه» را بزنید.</p>
<h2>۴) قبل از پرداخت در فروشگاه</h2>
<ul>
<li>نوع ظرفیت همان آفر را دوباره بخوانید</li>
<li>موجودی و شرایط فروشگاه را چک کنید</li>
<li>اگر حضوری می‌خرید، از <a href="/games/physical">بخش حضوری</a> استفاده کنید</li>
</ul>
<p>جمع‌بندی: شفافیت مسیر مهم‌تر از ارزان‌ترین عدد مبهم است. شروع سریع: <a href="/games">مقایسه قیمت اکانت قانونی</a>.</p>
{_faq_html([
    (
        'ارزان‌ترین آفر همیشه بهتر است؟',
        'نه. اول ظرفیت و شرایط فروشگاه را چک کنید؛ بعد قیمت را مقایسه کنید.',
    ),
    (
        'ظرفیت ۱ و ۳ چه فرقی دارند؟',
        '۱ فقط آفلاین است؛ ۳ فقط آنلاین. جزئیات در راهنمای ظرفیت‌هاست.',
    ),
    (
        'Coremega از کجا درآمد دارد؟',
        'از مدل رفرال/همکاری با فروشگاه‌ها. رتبهٔ قیمت دستکاری نمی‌شود.',
    ),
])}
""".strip(),
    },
    # Older pillars kept so existing URLs stay published.
    {
        'slug': 'kharid-account-borderlands-4',
        'title': 'Borderlands 4 legal account buying guide',
        'title_fa': 'خرید اکانت قانونی Borderlands 4 — مقایسه قیمت بدون سردرگمی',
        'excerpt_fa': (
            'راهنمای کوتاه خرید اکانت قانونی بوردرلندز ۴: ظرفیت، مقایسه قیمت فروشگاه‌ها '
            'و چیزهایی که قبل از پرداخت باید چک کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-borderlands4.jpg',
        'game_ids': ['ps-borderlands4'],
        'body_fa': f"""
<p class="blog-lead"><strong>Borderlands 4</strong> از همان بازی‌هایی است که هم تک‌نفره و هم کوآپ آنلاین طرفدار دارد. برای همین موقع خرید اکانت قانونی، انتخاب ظرفیت مهم‌تر از چند هزار تومان اختلاف قیمت است.</p>
<h2>اکانت قانونی یعنی چه؟</h2>
<p>یعنی مسیر خرید شفاف از فروشگاه واقعی، با نوع ظرفیت مشخص — نه وعدهٔ مبهم. خلاصهٔ موضوع در <a href="/guides/legal-ps-accounts">اکانت قانونی</a>.</p>
<h2>ظرفیت را با سبک لوترشوتینگ هماهنگ کنید</h2>
<p>اگر با دوست آنلاین بازی می‌کنید، معمولاً ظرفیت ۲ یا ۳ منطقی‌تر است. اگر بیشتر آفلاین و داستان می‌روید، جزئیات هر آفر را در جدول قیمت ببینید. راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>مقایسه قیمت در Coremega</h2>
<p>در صفحهٔ <a href="/game/ps-borderlands4">قیمت اکانت Borderlands 4</a> فروشگاه‌ها را یک‌جا ببینید. رتبهٔ قیمت دستکاری نمی‌شود؛ خرید در سایت همان فروشگاه انجام می‌شود.</p>
{_cta('ps-borderlands4', 'مقایسه قیمت Borderlands 4')}
{_faq_html([
    (
        'برای کوآپ کدام ظرفیت؟',
        'معمولاً ۲ یا ۳؛ ظرفیت ۱ فقط آفلاین است.',
    ),
    (
        'از کجا قیمت ببینم؟',
        'از صفحهٔ مقایسه قیمت همین بازی در Coremega.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'kharid-account-spiderman-2',
        'title': 'Spider-Man 2 legal account price guide',
        'title_fa': 'خرید اکانت قانونی اسپایدرمن ۲ — مقایسه قیمت و ظرفیت',
        'excerpt_fa': (
            'اگر دنبال خرید اکانت قانونی Marvel’s Spider-Man 2 هستید، ظرفیت را با سبک '
            'بازی‌تان هماهنگ کنید و قیمت فروشگاه‌ها را در Coremega ببینید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-spiderman2.jpg',
        'game_ids': ['ps-spiderman2'],
        'body_fa': f"""
<p class="blog-lead">برای خیلی‌ها سرچ «<strong>خرید اکانت قانونی اسپایدرمن ۲</strong>» یعنی پیدا کردن مسیر شفاف قبل از پرداخت. ارزان‌ترین عدد اگر ظرفیت نامشخص باشد، خرید خوبی نیست.</p>
<h2>اول اکانت قانونی، بعد قیمت</h2>
<p>اکانت قانونی یعنی فروشگاه واقعی و ظرفیت مشخص. اگر تازه واردید، <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a> را بخوانید.</p>
<h2>ظرفیت مناسب برای اسپایدرمن ۲</h2>
<p>بیشتر گیمرها برای تجربه انعطاف‌پذیر سراغ ظرفیت ۲ می‌روند؛ اگر فقط آنلاین می‌خواهید، ظرفیت ۳ را هم در جدول ببینید. راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>مقایسه قیمت الان</h2>
{_cta('ps-spiderman2', 'مقایسه قیمت اکانت Spider-Man 2')}
<p>چک‌لیست عمومی قبل از پرداخت: <a href="/blog/checklist-kharid-account-ghanooni">چک‌لیست خرید اکانت قانونی</a>.</p>
{_faq_html([
    (
        'برای استوری Alone ظرفیت ۱ کافی است؟',
        'اغلب بله. برای انعطاف آنلاین/آفلاین ظرفیت ۲ را ببینید.',
    ),
    (
        'Coremega فروشنده است؟',
        'خیر؛ شبکه معرفی مشتری به فروشگاه‌ها و مراکز نصب بازی است.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'doom-dark-ages-zarfiat-account',
        'title': 'Doom The Dark Ages account capacity tips',
        'title_fa': 'DOOM: The Dark Ages — کدام ظرفیت اکانت برای شماست؟',
        'excerpt_fa': (
            'برای DOOM: The Dark Ages قبل از خرید اکانت قانونی، ظرفیت آفلاین/آنلاین '
            'را با سبک بازی‌تان چک کنید و قیمت فروشگاه‌ها را مقایسه کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-doom-dark-ages.jpg',
        'game_ids': ['ps-doom-dark-ages'],
        'body_fa': f"""
<p class="blog-lead">شوترهای DOOM معمولاً هم کمپین قوی دارند هم لحظه‌های آنلاین. اگر دنبال <strong>قیمت اکانت DOOM: The Dark Ages</strong> هستید، اول مشخص کنید بیشتر آفلاین می‌روید یا همیشه آنلاینید.</p>
<h2>سه ظرفیت، سه تجربه</h2>
<p><strong>ظرفیت ۱</strong> برای تجربه آفلاین · <strong>ظرفیت ۲</strong> برای انعطاف آنلاین/آفلاین · <strong>ظرفیت ۳</strong> برای آنلاین اقتصادی. توضیح کامل: <a href="/guides/ps-account-capacities">راهنمای ظرفیت‌ها</a>.</p>
<h2>مقایسه قیمت الان</h2>
{_cta('ps-doom-dark-ages', 'مقایسه قیمت اکانت DOOM: The Dark Ages')}
<p>اگر تازه با مفهوم اکانت قانونی آشنا شده‌اید، <a href="/guides/legal-ps-accounts">این راهنما</a> را بخوانید، بعد به <a href="/games">کاتالوگ بازی‌ها</a> برگردید.</p>
{_faq_html([
    (
        'کمپین Alone با کدام ظرفیت؟',
        'ظرفیت ۱ معمولاً کافی است؛ برای آنلاین ۲ یا ۳ را ببینید.',
    ),
    (
        'از کجا قیمت به‌روز ببینم؟',
        'از صفحهٔ مقایسه قیمت همین بازی در Coremega.',
    ),
])}
""".strip(),
    },
    {
        'slug': 'barrasi-the-blood-of-dawnwalker',
        'title': 'The Blood of Dawnwalker gamer review',
        'title_fa': 'The Blood of Dawnwalker؛ روز انسان، شب خون',
        'excerpt_fa': (
            'The Blood of Dawnwalker از نگاه گیمر ایرانی: روز انسان، شب خون‌آشام، '
            'سی روز برای خانواده. نقد و اسکرین از خود بازی — نه عدد ساختگی قیمت.'
        ),
        'cover_image': 'https://coremega.ir/blog-media/dawnwalker-town.webp',
        'game_ids': ['ps-the-blood-of-dawnwalker'],
        'body_fa': f"""
<section class="blog-story" aria-label="نقد و بررسی The Blood of Dawnwalker">
<p class="blog-story-kicker">نقد و بررسی · The Blood of Dawnwalker · ۶ سپتامبر ۲۰۲۶</p>
<p class="blog-lead">یه IP تازه است، ولی حس‌ش برای گیمر ایرانی آشناست: جهان قرون‌وسطایی، مأموریت سنگین، و آدمی که شب و روزش یکی نیست. <strong>The Blood of Dawnwalker</strong> را استودیو <strong>Rebel Wolves</strong> ساخته — تیمی که ریشه‌اش به <strong>Witcher 3</strong> می‌رسد — و <strong>Bandai Namco</strong> منتشرش کرده. ۳ سپتامبر ۲۰۲۶ روی <strong>PlayStation 5</strong>، Xbox Series و PC آمد. این مطلب ترجمهٔ نقد خارجی نیست. از نگاه گیمر می‌نویسم؛ نمرهٔ منتقد را جدا می‌گذارم؛ پایان را لو نمی‌دهم.</p>

<p class="blog-story-punch"><strong>حلقهٔ بازی این است: Coen روز انسان است و شب خون‌آشام. خانواده در خطر است. ساعت حدود سی روز جلو می‌رود. هر مأموریتی که برمی‌داری، زمان می‌برد.</strong></p>

<blockquote class="blog-story-pull">
<p>دشمن فقط هیولا نیست. دشمن ساعت است. اگه همه‌چیز را بخواهی، به همه نمی‌رسی.</p>
</blockquote>

{_dawn_shot(
    'town',
    'میدان شهر The Blood of Dawnwalker در روز',
    'اسکرین از خود بازی: میدان آفتابی، مغازه، کوه برفی پشت‌سر. این همان دنیایی است که شب، رنگ دیگری می‌گیرد.',
)}

<h2>این بازی اصلاً چیست؟</h2>
<p>اکشن‌آرپی‌جی جهان‌باز با فانتزی تاریک. قرن چهاردهم اروپا. تو <strong>Coen</strong> را بازی می‌کنی. روز با شمشیر و بدن انسان جلو می‌روی؛ شب شکل و توانایی عوض می‌شه. دره پر از راز است؛ مسیر نجات خانواده را خودت شکل می‌دهی. این‌ها را ناشر در معرفی رسمی نوشته — حدس کانال تلگرام نیست.</p>
<p>موتور <strong>Unreal Engine 5</strong> است. تصویر را از روی اسکرین می‌بینی، نه از کاور تبلیغ.</p>

{_story_beats([
    (
        'روز',
        'انسان در شهر و جاده',
        'راه می‌روی، حرف می‌زنی، با شمشیر و تبر می‌جنگی. مردم میدان را می‌بینی. برای گیمری که Witcher دوست دارد، این لایه آشناست.',
    ),
    (
        'شب',
        'خون‌آشام در کوچه و جنگل',
        'حلقه عوض می‌شه: توانایی دیگر، راز دیگر، راه دیگر برای همان هدف. دو بیلد جدا نیست؛ دو نیمه از یک نفر است.',
    ),
    (
        'ساعت',
        'حدود سی روز',
        'هر کوئست زمان را جلو می‌برد. نمی‌شه همه را نجات داد. این فشار، هویت بازی است — نه یک تایمر تزئینی.',
    ),
])}

{_dawn_shot(
    'combat',
    'مبارزه روز The Blood of Dawnwalker با موجود بال‌دار',
    'روز، کوه و برج و موجودی که از آسمان می‌آید. مبارزه‌اش از نظر منتقدها نقطهٔ قوت مطلق نیست؛ ولی تصویر دنیا را می‌سازد.',
)}

<h2>از نگاه گیمر چه حسی دارد؟</h2>
<p>اگه برای «یه خون‌آشام قشنگ بزنم» آمده‌ای، نصف بازی را نفهمیده‌ای. روز باید آدم باشی. شب باید انتخاب کنی چقدر هیولا می‌شوی. این دوقطبی همان چیزی است که بعد از یک ساعت در سرت می‌ماند.</p>
<p>اگه برای استوری آمده‌ای، فشار زمان مهم‌تر از لوت است. مأموریت فرعی قشنگ ممکن است روزی را بسوزاند که برای خانواده لازم داشتی. این را قبل از ورود به سیو دوم باید بدانی.</p>

{_dawn_shot(
    'night',
    'درگیری شب در کوچه The Blood of Dawnwalker',
    'شب، کوچه خیس، جرقهٔ شمشیر، لباس چهارخونهٔ نگهبان. حس بازی اینجاست، نه در تریلر لوگو.',
)}

{_dawn_shot(
    'nightform',
    'حالت شب Coen در جنگل قرمز The Blood of Dawnwalker',
    'جنگل قرمز و شمشیر با نقش. اسپویل مهارت نمی‌نویسم؛ فقط همان شبی که گیمر ایرانی با یک اسکرین می‌فهمد بازی چیست.',
)}

{_dawn_shot(
    'coen',
    'کلوزآپ Coen و نشان‌های شب در The Blood of Dawnwalker',
    'بدن Coen داستان را بدون دیالوگ می‌گوید. جزئیات چهره و نقش را از خود بازی برداشته‌ایم، نه از هوش مصنوعی.',
)}

<h2>منتقدها چه گفتند — و چه نگفتند</h2>
<p>اوایل سپتامبر ۲۰۲۶ میانگین <strong>OpenCritic</strong> حدود <strong>۸۴</strong> بود؛ یعنی بین RPGهای امسال بالا می‌ایستد، ولی شاهکار بی‌نقص اعلام نشده. ستایش تکراری نقدها: قصه، شخصیت، کوئست، و اینکه جهان به انتخاب‌ت جواب می‌دهد. گلایه تکراری: مبارزه گاهی خام است، بعضی سیستم‌ها سنگین می‌شوند، و نسخه <strong>PC</strong> لانچ ناهموارتری داشت — استاتتر، کرش شیدر، وصله از راه رسید.</p>
<p class="blog-story-punch"><strong>نمره منتقد شروع بحث است، نه حکم خرید. گیمر ایرانی باید بپرسد: PS5 می‌خوای یا PC؟ برای استوری آمده‌ای یا برای بیلد خون‌آشام؟</strong></p>
<p>شایعه را از فکت جدا کن. «همه سیستم‌ها بی‌نقص‌اند» فکت نیست. «استودیو گفت فروش از یک میلیون گذشته، حدود ۴۸ ساعت بعد از لانچ» فکت است — خودشان اعلام کردند. سهم دقیق Steam و کنسول را اینجا عددسازی نمی‌کنم.</p>

{_dawn_shot(
    'court',
    'چهره‌های قدرت در کلیسای The Blood of Dawnwalker',
    'قدرت دره فقط در میدان نیست. اسم و پایان‌شان را لو نمی‌دهم؛ فقط فضا را می‌بینی.',
)}

<h2>برای گیمر ایرانی الان چه کار دارد؟</h2>
<p>کمپین تک‌نفره است. اگه برای داستان می‌آیی، اول ادیشن و ظرفیت را بخوان، بعد قیمت را همان روز ببین — نه اسکرین دیروز کانال. Coremega فروشنده نیست؛ جدول فروشگاه‌های واقعی را کنار هم می‌گذارد.</p>
<p>عدد تومان ثابت نمی‌نویسم. بازار ایران همان روز عوض می‌شه. موج جدا برای گشتن قیمت اکانت می‌ماند؛ این مطلب معرفی و بررسی است.</p>
<ul>
<li><a href="/game/ps-the-blood-of-dawnwalker">جدول قیمت اکانت قانونی The Blood of Dawnwalker</a></li>
<li><a href="/blog/khabar-dawnwalker-boss-dadgah">باس‌های دادگاه Dawnwalker</a></li>
<li><a href="/blog/khabar-dawnwalker-infamy-ahkam">احکام Infamy دادگاه</a></li>
<li><a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></li>
<li><a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a></li>
</ul>

{_cta('ps-the-blood-of-dawnwalker', 'جدول قیمت Dawnwalker را همین حالا ببین')}

<p>منبع معرفی رسمی: صفحه Bandai Namco و dawnwalkergame.com. نمره: OpenCritic اوایل سپتامبر ۲۰۲۶. فروش یک‌میلیون: اعلام استودیو Rebel Wolves. اسکرین‌ها از گیم‌پلی خود بازی‌اند، نه تصویر ساخته‌شده.</p>
</section>

{_faq_html([
    (
        'The Blood of Dawnwalker چیست؟',
        'اکشن‌آرپی‌جی جهان‌باز فانتزی تاریک از Rebel Wolves با انتشار Bandai Namco. نقش Coen را می‌گیری: روز انسان، شب خون‌آشام.',
    ),
    (
        'کی منتشر شد؟',
        '۳ سپتامبر ۲۰۲۶ روی PlayStation 5، Xbox Series X|S و PC.',
    ),
    (
        'برای گیمر ایرانی می‌ارزه؟',
        'اگر Witcherگونه با فشار زمان می‌خواهی، بله ارزش نگاه دارد. اگر فقط مبارزه‌ی روان AAA می‌خواهی، نقدها همان نقطه را ضعیف‌تر دیده‌اند. نسخه PC لانچ شلوغ‌تری از نظر باگ داشت.',
    ),
    (
        'نمره منتقدها چند است؟',
        'اوایل سپتامبر ۲۰۲۶ حدود ۸۴ روی OpenCritic. این میانگین نقد است، نه نمره یک سایت.',
    ),
    (
        'قیمت اکانت قانونی چقدر است؟',
        'یک عدد ثابت نمی‌نویسیم. همان روز جدول فروشگاه‌ها را در صفحه بازی مقایسه کن. Coremega فروشنده نیست.',
    ),
])}
""".strip(),
    },
    {
        'slug': DAWNWALKER_BOSS_SLUG,
        'title': 'The Blood of Dawnwalker court bosses guide',
        'title_fa': 'باس‌های دادگاه در The Blood of Dawnwalker',
        'excerpt_fa': (
            'سه بویار را با خراب‌کاری در قلمروشان به خشم می‌کشی؛ برنسیس دیرتر می‌آید. '
            'ترتیب و ترفند، بدون اسپویل داستان. قیمت را از جدول همان روز ببین.'
        ),
        'cover_image': 'https://coremega.ir/blog-media/dawnwalker-court.webp',
        'game_ids': [DAWNWALKER_GAME_ID],
        'body_fa': f"""
<section class="blog-story" aria-label="باس‌های دادگاه Dawnwalker">
<p class="blog-story-kicker">راهنما · The Blood of Dawnwalker · دادگاه</p>
<p class="blog-lead">دادگاه خون‌آشام چهار رئیس دارد. سه‌تا را وسط کمپین، با خراب‌کاری در قلمروشان، به خشم می‌کشی؛ چهارمی دیرتر می‌آید. این راهنما ترتیب و ترفند است، نه اسپویل داستان.</p>
<p class="blog-story-punch"><strong>آمبروس، باکیر و زانته هر کدام عملیات خودشان را دارند. خشمشان که پر شود، کوئست باس باز می‌شود. برنسیس جداست و تقریباً اواخر بازی است.</strong></p>
<p>اسم بازی را لاتین درست بنویس: <strong>The Blood of Dawnwalker</strong>. قهرمان <strong>کوئن</strong> است. نقشه <strong>Vale Sangora</strong>.</p>
<p>جزئیات منوی دادگاه و سطح Infamy را در <a href="/blog/{DAWNWALKER_INFAMY_SLUG}">راهنمای احکام بدنامی</a> بخوان؛ این‌جا فقط باس‌هاست. معرفی گیمرانه: <a href="/blog/{DAWNWALKER_REVIEW_SLUG}">نقد Dawnwalker</a>.</p>

{_dawn_shot(
    'court',
    'چهره‌های قدرت دادگاه در The Blood of Dawnwalker',
    'اسکرین از خود بازی. اسم پایان را لو نمی‌دهیم؛ فقط فضا را می‌بینی.',
)}

<h2>چطور باس باز می‌شود</h2>
<p>روی عملیات هر بویار بزن تا خشمش بالا برود. حداکثر که شد، یک کوئست مهم می‌آید و می‌تونی باهاش بجنگی.</p>
<p>بعد از برد، انتخاب داری: کامل بکشیش، یا خونش را بنوشی تا یک توانایی خون‌آشامی بگیری. روحشان هم ممکن است گاهی حرف بزند — گیم‌پلی است، داستان را لو نمی‌دهیم.</p>
<p class="blog-story-punch"><strong>قبل از دوئل، سلاح و زرۀ لجندری بگذار و اسکل‌های درست را بردار. اینا دشمن معمولی نیستن.</strong></p>
<p>یک لرد خون‌آشام قوی دیگر هم در Vale Sangora هست؛ فقط وسط کوئست همراه <strong>Lacra: Our Rotten Roots</strong> می‌بینیش. این‌جا اسپویلش نمی‌کنیم.</p>

<h2>آمبروس — مشت راست کنیاز</h2>
<p>شمال Vale Sangora دست آمبروس است. احتمالاً زود با سربازهاش روبه‌رو می‌شی. کوئستش یک دوئل یک‌به‌یک است؛ قدرت را به ظرافت ترجیح می‌دهد.</p>
<p>جهش شکافنده: عقب می‌رود، آماده می‌شود، بعد از راه دور به جایی که ایستادی می‌زند.</p>
<p>برش هشت‌لایه: آماده می‌شود و جلو می‌آید با چند ضربه پشت‌سرهم.</p>
<p>رد کردن گاردش سخت است. بلوک کامل بگیر، بعد ری‌اکشن بزن تا آسیب بره.</p>
<p>سپر اسکارلت: وقتی شیلدش بالاست، اگه بزنی هیل می‌شود. صبر کن شیلد بره.</p>
<p>اواخر فایت، وقتی کم‌جون شد، هی تلپورت می‌کند و روی موقعیتت می‌زند.</p>
<p>اگه کوئست مرتبط را زده باشی، یک سم ناتوان‌کننده روی او می‌ماند و کافی است از ضربه‌هاش در بری تا بیفتد. جزئیات همان کوئست: <strong>Golden Glove / Bitter Toast</strong>.</p>

<h2>باکیر — خان دیوانه</h2>
<p>باکیر زمانی خان یک خانات فراموش‌شده بود. حالا با حریف‌ها بازی می‌کند و می‌کشاندشان تو مسابقه مرگ.</p>
<p>نزدیک که باشی مشت‌باران می‌کند. از راه دور هم ممکن است لگد بزند. حرکت موردعلاقه‌اش کوبیدن زمین است؛ یک خط خونین مستقیم می‌آید.</p>
<p>کوئست باسش <strong>The Lunar Game</strong> است: یک نبرد رویال با تجهیزات سطح پایین. تمام مدت نباید مشکوک بشی — یعنی توانایی خون‌آشامی را این‌جا خرج نکن.</p>

<h2>زانته — معشوقه تاریکی</h2>
<p>زانته جادوگر است و در <strong>Howling Keep</strong> می‌جنگیش. این فایت مال کوئست <strong>چرخه عشق</strong> است؛ هدف اول اینه که با فانوس به اتاق‌های دیگر قلعه برسی.</p>
<p>لیست مهارت‌های جدا را این‌جا حدس نمی‌زنیم. چیزی که قطعیه: قلعه، فانوس، بعد خود زانته.</p>
<p>برنسیس رهبر دادگاه است و جدا از این سه عملیات وسط کمپین می‌آید. پایان بازی را نمی‌نویسیم.</p>

<p>کورمگا فروشنده نیست. هاب خرید همان جدول قیمت است — نه این راهنما.</p>
{_dawnwalker_hub_links()}
{_cta(DAWNWALKER_GAME_ID, 'جدول قیمت The Blood of Dawnwalker')}
</section>

{_faq_html([
    (
        'باس‌های دادگاه Dawnwalker کجا خوانده می‌شود؟',
        'همین مطلب. احکام Infamy صفحه جدا دارد. معرفی گیمرانه هم جداست. خرید از جدول قیمت همان بازی.',
    ),
    (
        'قیمت اکانت را از کجا ببینم؟',
        'از صفحه مقایسه قیمت The Blood of Dawnwalker در Coremega. عدد ثابت در مطلب نمی‌نویسیم.',
    ),
])}
""".strip(),
    },
    {
        'slug': DAWNWALKER_INFAMY_SLUG,
        'title': 'The Blood of Dawnwalker Infamy edicts guide',
        'title_fa': 'احکام Infamy دادگاه در The Blood of Dawnwalker',
        'excerpt_fa': (
            'Infamy یعنی چقدر عملیات دادگاه را به‌هم زدی. احکام می‌مانند؛ '
            'مثل Wanted، فقط جریمه‌اش دائمی است. قیمت اکانت را از جدول ببین.'
        ),
        'cover_image': 'https://coremega.ir/blog-media/dawnwalker-nightform.webp',
        'game_ids': [DAWNWALKER_GAME_ID],
        'body_fa': f"""
<section class="blog-story" aria-label="احکام Infamy دادگاه Dawnwalker">
<p class="blog-story-kicker">راهنما · The Blood of Dawnwalker · Infamy</p>
<p class="blog-lead">Infamy یعنی چقدر عملیات بویارهای خون‌آشام را در Vale Sangora به‌هم زدی. هر سطح یک حکم جدید می‌آورد — شبیه Wanted، فقط این‌بار جریمه‌ها می‌مانند.</p>
<p class="blog-story-punch"><strong>منوی دادگاه را باز کن: برنسیس و سه ستوانش آمبروس، باکیر و زانته. الماس کنار پرتره عملیات است؛ رنگ پرتره می‌گوید فعال‌اند، عصبانی‌اند یا شکست خورده‌اند.</strong></p>
<p>بازی <strong>The Blood of Dawnwalker</strong> است. قهرمان <strong>کوئن</strong>. این مطلب راهنمای سیستم است، نه اسپویل داستان.</p>
<p>اگه دنبال خود فایت‌ها هستی: <a href="/blog/{DAWNWALKER_BOSS_SLUG}">راهنمای باس‌های دادگاه</a>. معرفی گیمرانه: <a href="/blog/{DAWNWALKER_REVIEW_SLUG}">نقد Dawnwalker</a>.</p>

{_dawn_shot(
    'nightform',
    'حالت شب Coen در The Blood of Dawnwalker',
    'اسکرین از خود بازی. Infamy روی همین حلقه سوار است؛ احکام می‌مانند.',
)}

<h2>منوی دادگاه چه می‌گوید</h2>
<p>از منوی دادگاه Infamy را می‌بینی. روی پرتره که کلیک کنی، نوار خشم همان بویار می‌آید.</p>
<p>پیپ‌های کوچک‌تر مأموریت‌اند. کلیک کن و از ژورنال دنبال کن تا روی نقشه راحت‌تر پیداشان کنی.</p>
<p>پایین پنل، سطح Infamy فعلی‌ات است.</p>

<h2>هر بویار چه کار می‌کند</h2>
<p>آمبروس شمال Vale Sangora را دارد: عشر خون و حمل‌ونقل.</p>
<p>باکیر جنوب‌غربی را کنترل می‌کند: الکل را با خون قاطی می‌کند و مردم را در تپه‌ها مجازات می‌کند.</p>
<p>زانته تحقیق باطنی می‌کند و برای آزمایش‌هایش آدم می‌رباید. جزئیات داستان را همین‌جا کش نمی‌دهیم.</p>
<p class="blog-story-punch"><strong>بیشتر این فعالیت‌ها ۳ تکه زمان می‌گیرند. اگه می‌خوای چندتا را پشت‌سرهم بزنی، باید زمان را حساب کنی. بعضی‌ها تا سرنخ پیدا نکنی اصلاً باز نمی‌شوند.</strong></p>
<p>آمبروس: اردوگاه پردازش اسیر — برو پست استونوارد، اسیرها را آزاد کن. در مسیر The Firebrand / Under Watchful Eyes.</p>
<p>باکیر: روستای یوریاش — متحدش کن یا نابود. در مسیر آهنگ کوه.</p>
<p>زانته: ساخت گارگویل — از تله ستاره‌شناس فرار کن و Home Sweet Home را تمام کن.</p>

<h2>احکام Infamy؛ سطح ۱ تا ۹</h2>
<p>هر فعالیت Infamy را بالا می‌برد. سطح جدید که برسد، برنسیس اول صبح یک حکم صادر می‌کند — کات‌سین منادی با طومار.</p>
<p>سطح ۱: گشت اضافه در شهرک‌ها.</p>
<p>سطح ۲: پست بازرسی نظامی در دره.</p>
<p>سطح ۳: قیمت‌ها در دره بالا می‌رود.</p>
<p>سطح ۴: سرباز بیشتر در جاده‌ها؛ فرمانده‌ها کوئن را می‌شناسند.</p>
<p>سطح ۵: بین غروب و سحر آدم کمتری بیرون است.</p>
<p>سطح ۶: پست بازرسی بیشتر و باز افزایش قیمت.</p>
<p>سطح ۷: شکارچی سر در دره؛ همه سربازها کوئن را می‌شناسند.</p>
<p>سطح ۸: همه سربازها قوی‌تر می‌شوند.</p>
<p>سطح ۹: دروازه شهر Svartrau بسته است.</p>
<p class="blog-story-punch"><strong>مثل ستارهٔ تحت تعقیب GTA فکر کن، با این فرق که احکام می‌مانند. سطح ۸ مبارزه را سخت می‌کند. سطح ۹ ورود به Svartrau را دردسر می‌کند — شب از دیوار بالا برو یا روز دنبال شکاف بگرد.</strong></p>
<p>پیشنهاد منبع همین است: ده‌ها ساعت اول را روی گشت و مأموریت‌های غیرمرتبط با دادگاه بگذار. اگه ساید کوئست زیاد زده باشی، فشار احکام کمتر حس می‌شود.</p>
<p>بویار که به اندازه عصبانی شود، بعضی NPCها ممکن است از نقشه‌ای برای زدنش حرف بزنند.</p>
<p>از Infamy سطح ۴، مرحله اول کوئست <strong>Where Loyalty Lies</strong> شروع می‌شود. بقیه‌اش را حدس نمی‌زنیم.</p>

<p>کورمگا فروشنده نیست. هاب خرید همان جدول قیمت است — نه این راهنما.</p>
{_dawnwalker_hub_links()}
{_cta(DAWNWALKER_GAME_ID, 'جدول قیمت The Blood of Dawnwalker')}
</section>

{_faq_html([
    (
        'Infamy در Dawnwalker چیست؟',
        'سطح به‌هم‌زدن عملیات دادگاه. هر سطح یک حکم ماندگار می‌آورد. باس‌ها صفحه جدا دارند.',
    ),
    (
        'قیمت اکانت را از کجا ببینم؟',
        'از صفحه مقایسه قیمت The Blood of Dawnwalker در Coremega. عدد ثابت در مطلب نمی‌نویسیم.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_UNLOCK_TIMES_SLUG,
        'title': 'GTA 6 unlock times differ by PlayStation store region',
        'title_fa': 'ساعت لانچ GTA 6 دور دنیا یکی نیست',
        'excerpt_fa': (
            'GTA 6 می\u200cآد ۱۹ نوامبر؛ ولی PS5 و Xbox یه ساعت جهانی باز نمی\u200cشن. ریجن اکانت مشخص می\u200cکنه کی دستت می\u200cرسه.'
        ),
        'cover_image': '/media/blog/cover-67903972b7-f50f6b7bb6.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<section class="blog-story" aria-label="ساعت لانچ GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · لانچ · سپتامبر ۲۰۲۶</p>
<p class="blog-lead"><strong>GTA 6</strong> روی <strong>PS5</strong> و <strong>Xbox Series X|S</strong> می‌آد ۱۹ نوامبر. ولی این یعنی همه‌جا نیمه‌شب همون روز باز می‌شه؟ نه. <a href="https://www.eurogamer.net/gta-6-worldwide-release-unlock-times-ps5-xbox-series-x-s" rel="noopener noreferrer" target="_blank">Eurogamer</a> از جدول استور نوشته ساعت‌ها غلتانن.</p>

<p class="blog-story-punch"><strong>برای PlayStation حدود ۱۵ منطقه جدا هست. اگه دیجیتال پیش‌خرید کرده باشی، ساعت باز شدن مال ریجن همون اکانتـه؛ نه جایی که نشستی.</strong></p>

<p>یعنی اگه تو کانادایی و از استور انگلیس خریدی، با انگلیس باز می‌شه. جابه‌جا شدن فیزیکی کمکت نمی‌کنه.</p>

<h2>کی اول می‌گیره؟</h2>
<p>طرفدارها از داده استور درآوردن فاصله حدود ۱۹ ساعته: زودترین حدود ۱۱ به وقت جهانی ۱۸ نوامبر، دیرترین حدود ۶ به وقت جهانی ۱۹ نوامبر. نیوزیلند معمولاً اوله؛ مکزیک و چند کشور آمریکای مرکزی آخر.</p>
<p>برای چند کشور اصلاً ساعت روی صفحه استور نیست. این رو Eurogamer از همون جدول آورده، نه از اعلام جداگانه Rockstar.</p>

<p class="blog-story-punch"><strong>شایعه ساعت جهانی واحد نیست. فکت همین جدول ریجنـه. عدد تومان هم از این خبر درنمیاد.</strong></p>

<h2>Xbox چی؟</h2>
<p>روی Xbox می‌شه ریجن سیستم رو عوض کرد. همون ترفند نیوزیلند که برای Call of Duty هم بلدن، این‌جا هم کار می‌کنه. این ترفند PlayStation دیجیتال نیست.</p>
<p>نسخه فیزیکی کد داخل جعبه‌ست و قفل ریجن داره. Rockstar گفته کد رو باید تو همون کشوری فعال کنی که خریدیش.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> است. PC همزمان نمیاد. کورمگا فروشنده نیست.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>این جدول ریجن ادیشن یا ظرفیت رو عوض نمی‌کنه. مسیر همونه: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-gta6">مقایسه قیمت اکانت GTA 6</a></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>ساعت لانچ GTA 6 دنیا یکی‌ئه؟</summary><div class="blog-faq-a"><p>خیر؛ Eurogamer از جدول استور نوشته PS5 چند ریجن جدا داره. ریجن اکانت مشخص می‌کنه کی باز می‌شه.</p></div></details>
<details class="blog-faq-item"><summary>روی Xbox می‌شه زودتر زد؟</summary><div class="blog-faq-a"><p>آره؛ روی Xbox می‌شه ریجن سیستم رو عوض کرد. همون ترفند نیوزیلند که برای Call of Duty بلدن.</p></div></details>
<details class="blog-faq-item"><summary>نسخه فیزیکی ریجن‌لاک داره؟</summary><div class="blog-faq-a"><p>آره؛ کد داخل جعبه قفل ریجن داره. Rockstar گفته همون کشور خرید رو فعال کن.</p></div></details>
<details class="blog-faq-item"><summary>قیمت اکانت قانونی GTA 6 چقدره؟</summary><div class="blog-faq-a"><p>عدد تومان ثابت اینجا نمی‌نویسیم. ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.</p></div></details>
</section>

""".strip(),
    },
    {
        'slug': GTA6_ALBUM_SLUG,
        'title': 'GTA 6 song list and where to play the tracks',
        'title_fa': 'لیست آهنگ GTA 6؛ پخش آهنگ GTA 6 این‌جاست',
        'excerpt_fa': (
            'لیست آهنگ GTA 6 و پخش آهنگ GTA 6 همین صفحه است. '
            'فایل دانلود آهنگ‌های GTA 6 این‌جا نیست؛ اسم‌ها و دکمهٔ پخش هست.'
        ),
        'cover_image': '/blog-media/gta6-the-album-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="لیست آهنگ GTA 6">
<p class="blog-story-kicker">لیست · GTA 6 · موسیقی · سپتامبر ۲۰۲۶</p>
<p class="blog-lead"><strong>لیست آهنگ GTA 6</strong> همین صفحه است و <strong>پخش آهنگ GTA 6</strong> با دکمهٔ پایین می‌رود روی تلگرام کورمگا. فایل دانلود این‌جا نیست.</p>
<p>دو تای اول را خود تریلر پخش کرده: <strong>Hot Together</strong> از The Pointer Sisters، و <strong>Love Is a Long Road</strong> از Tom Petty. کاور مال <strong>Grand Theft Auto VI: The Album</strong> است؛ اسم‌های پایین فهرست آن آلبوم نیستند.</p>

<p class="blog-story-punch"><strong>چی قطعیه: همون دو آهنگ تریلر. چی این صفحه است: هفتاد و هشت اسم، به همین ترتیب، برای شب نئون. راکستار این لیست را به‌عنوان رادیو بازی نداده.</strong></p>

<p class="blog-cta"><a class="blog-cta-link blog-play-link" href="https://t.me/coremega_game/69" target="_blank" rel="noopener noreferrer"><img class="blog-play-note" src="/blog-media/music-note.svg" alt="" width="20" height="20" />پخش آهنگ</a></p>

{_story_frame(
    src='/blog-media/gta6-the-album-cover.webp',
    alt='کاور Grand Theft Auto VI: The Album؛ لوسیا و جیسون، فلامینگو و صفحهٔ صورتی',
    caption='کاور آلبوم رسمی. لیست پایین مال همان آلبوم نیست.',
)}

<h2>همهٔ اسم‌ها</h2>
<p>اگه از بالا بروی پایین، می‌شه از دو تای تریلر شروع کرد و رفت تا ته، جایی که Aves 49 و Phenomeno و Zinho نشسته‌اند.</p>
<ul>
<li><strong>Hot Together</strong> — The Pointer Sisters</li>
<li><strong>Love Is A Long Road</strong> — Tom Petty</li>
<li><strong>Dead to Me</strong> — Maximum Love</li>
<li><strong>Temptation</strong> — OMA</li>
<li><strong>Little Dark Age</strong> — MGMT</li>
<li><strong>Calling on a Feeling</strong> — Maximum Love</li>
<li><strong>Midnight City</strong> — M83</li>
<li><strong>Everybody Wants To Rule The World</strong> — Tears for Fears</li>
<li><strong>One Right Now</strong> — Post Malone</li>
<li><strong>A Star Will Rise</strong> — Maximum Love</li>
<li><strong>Pookie</strong> — Aya Nakamura</li>
<li><strong>I Love Rock 'N Roll</strong> — Joan Jett &amp; the Blackhearts</li>
<li><strong>Feel Good Inc.</strong> — Gorillaz</li>
<li><strong>Pink Ocean</strong> — The Voidz</li>
<li><strong>Forever</strong> — Maximum Love</li>
<li><strong>Everlong</strong> — Foo Fighters</li>
<li><strong>Liquid Reign</strong> — Dark Stares</li>
<li><strong>Future Starts Slow</strong> — The Kills</li>
<li><strong>Red Lights</strong> — Maximum Love</li>
<li><strong>One More Time</strong> — Daft Punk</li>
<li><strong>Starfields</strong> — Maximum Love</li>
<li><strong>Ultrafiche of You</strong> — Com Truise</li>
<li><strong>Strange Times</strong> — The Black Keys</li>
<li><strong>Kerosene</strong> — Crystal Castles</li>
<li><strong>Odd Look</strong> — Kavinsky</li>
<li><strong>Sacrifice</strong> — The Weeknd</li>
<li><strong>Dream Getaway</strong> — Maximum Love</li>
<li><strong>Rock That Body</strong> — Black Eyed Peas</li>
<li><strong>Music Sounds Better With You (Radio Edit)</strong> — Stardust</li>
<li><strong>Da Funk</strong> — Daft Punk</li>
<li><strong>Cherry</strong> — Chromatics</li>
<li><strong>All My Heroes (ft. Sarah Rebecca)</strong> — Naeleck</li>
<li><strong>Living On My Own (No More Brothers Radio Mix)</strong> — Freddie Mercury</li>
<li><strong>Heavy Lies the Crown</strong> — Maximum Love</li>
<li><strong>Borderline</strong> — Tame Impala</li>
<li><strong>Save Your Tears</strong> — The Weeknd</li>
<li><strong>Memory</strong> — Com Truise</li>
<li><strong>I got the money</strong> — Aves 49</li>
<li><strong>You're On (feat. Kyan)</strong> — Madeon</li>
<li><strong>Vision</strong> — Maximum Love</li>
<li><strong>Black Hole Sun</strong> — Soundgarden</li>
<li><strong>Leave It In My Dreams</strong> — The Voidz</li>
<li><strong>So Far Away</strong> — Lazerhawk</li>
<li><strong>I Wonder</strong> — Kanye West</li>
<li><strong>Emotion</strong> — Daft Punk</li>
<li><strong>Brokendate</strong> — Com Truise</li>
<li><strong>Black Magic</strong> — Maximum Love</li>
<li><strong>Blinding Lights</strong> — The Weeknd</li>
<li><strong>Tainted Love</strong> — Soft Cell</li>
<li><strong>They Don't Love You Like I Do</strong> — Maximum Love</li>
<li><strong>Propagation</strong> — Com Truise</li>
<li><strong>The Perfect Girl</strong> — Mareux</li>
<li><strong>Nightcall</strong> — Kavinsky</li>
<li><strong>Take on Me</strong> — a-ha</li>
<li><strong>The Chain (2004 Remaster)</strong> — Fleetwood Mac</li>
<li><strong>Night Is on My Mind</strong> — Oliver</li>
<li><strong>Back it up</strong> — Fernando Sucré</li>
<li><strong>End of Line (From TRON: Legacy)</strong> — Daft Punk</li>
<li><strong>At The Door</strong> — The Strokes</li>
<li><strong>Meet Me Halfway</strong> — Black Eyed Peas</li>
<li><strong>The Perfect Girl (The Motion Retrowave Remix)</strong> — Mareux</li>
<li><strong>Signatune (Thomas Bangalter Edit)</strong> — DJ Mehdi</li>
<li><strong>Free Bird</strong> — Lynyrd Skynyrd</li>
<li><strong>I'll Be Around</strong> — Empire Of The Sun</li>
<li><strong>Jump in the Pool</strong> — Friendly Fires</li>
<li><strong>Moonlight</strong> — Death From Above 1979</li>
<li><strong>Robot Rock</strong> — Daft Punk</li>
<li><strong>Boy avec TB Prod (Exclu)</strong> — Phenomeno</li>
<li><strong>Praise God</strong> — Kanye West</li>
<li><strong>Pacific Coast Highway</strong> — Kavinsky</li>
<li><strong>It's My Life (1997 Remaster)</strong> — Talk Talk</li>
<li><strong>Énergie</strong> — Phenomeno</li>
<li><strong>Ma femme guinéenne</strong> — Fernando Sucré</li>
<li><strong>BoNiTa!</strong> — OMA</li>
<li><strong>C'EST GOOD</strong> — WIPI</li>
<li><strong>Road</strong> — Aves 49</li>
<li><strong>NANA</strong> — Zinho</li>
<li><strong>HUSTLER FREESTYLE 1</strong> — Aves 49</li>
</ul>

<blockquote class="blog-story-pull">
<p>تاریخ بازی همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. این لیست ادیشن و ظرفیت را عوض نمی‌کند.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>آهنگ مسیر اکانت را عوض نمی‌کند. ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_MIAMI_SIGN_SLUG}">تابلوی Vice City روی سقف میامی</a></li>
<li><a href="/blog/{GTA6_HEAT_SLUG}">Heat بعد از فرار؛ پلیس ولت نمی‌کنه</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'دانلود آهنگ‌های GTA 6 اینجاست؟',
        'خیر؛ فایل دانلود این صفحه نیست. لیست آهنگ GTA 6 و پخش آهنگ GTA 6 همین‌جاست.',
    ),
    (
        'این فهرست رسمی رادیو GTA 6 است؟',
        'خیر؛ راکستار ایستگاه‌ها را هنوز اسم‌به‌اسم نداده. دو آهنگ اول را تریلر پخش کرده. بقیه لیست شنیدنی همین صفحه است.',
    ),
    (
        'Hot Together تو تریلر بوده؟',
        'آره؛ تریلر دوم GTA 6 با The Pointer Sisters همین آهنگ را پخش کرده.',
    ),
    (
        'Love Is a Long Road هم رسمی است؟',
        'آره؛ تریلر اول با Tom Petty همین ترک را داشته.',
    ),
    (
        'بقیهٔ آهنگ‌ها هم داخل بازی تأیید شده؟',
        'خیر؛ از Dead to Me تا HUSTLER FREESTYLE 1 را برای حال همان شب جمع کردیم، نه از اعلام راکستار.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_POSTER_SLUG,
        'title': 'GTA 6 posters are up in British shops',
        'title_fa': 'پوستر GTA 6 رفت روی دیوار فروشگاه بریتانیا',
        'excerpt_fa': (
            'RockstarINTEL نوشته ۲۳ سپتامبر پوستر A1 بازی GTA 6 در فروشگاه‌هایی '
            'مثل Smyths دیده شده. ۶۷٫۹۹ پوند مال همان قفسه است، نه ایران.'
        ),
        'cover_image': '/blog-media/gta6-retail-case.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="پوستر فروشگاهی GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · فروشگاه · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">پوستر <strong>GTA 6</strong> رفته روی دیوار فروشگاه. <strong>RockstarINTEL</strong> ۲۳ سپتامبر ۲۰۲۶ نوشته در فروشگاه‌هایی مثل <strong>Smyths</strong> پوستر <strong>A1</strong> دیده شده. یعنی پیش‌خرید فیزیکی خارج شروع شده. قیمت اکانت ایران با این دیوار عوض نمی‌شه.</p>

<p class="blog-story-punch"><strong>چی قطعیه: همان گزارش ۲۳ سپتامبر، پوستر A1، ردهٔ موقت PEGI 18 روی پوستر، و پیش‌خرید کد داخل جعبه به قیمت ۶۷٫۹۹ پوند با تحویل از ۱۲ نوامبر. چی این عدد نیست: قیمت اکانت قانونی ایران.</strong></p>

<h2>پوستر کجاست؟</h2>
<p>Smyths یک فروشگاه اسباب‌بازی و بازی در بریتانیاست. RockstarINTEL نوشته پوستر دیواری A1 آن‌جا و فروشگاه‌های شبیه آن بالا رفته. A1 یک برگ بزرگ دیواری است، نه جلد جعبهٔ بازی.</p>
<p>قاب اول جعبهٔ فیزیکی PS5 است؛ جلو و پشتش. روی پشت، <strong>PEGI 18</strong> موقت چاپ شده و پیش‌خرید را به <strong>Vintage Vice City Pack</strong> وصل کرده. قاب دوم رندر جعبهٔ <strong>Ultimate Edition</strong> برای PS5 و Xbox است، نه عکس قفسهٔ Smyths.</p>

{_story_frame(
    src='/blog-media/gta6-retail-case.webp',
    alt='جعبهٔ فیزیکی PS5 از جلو و پشت؛ ۱۹ نوامبر ۲۰۲۶ و PEGI 18 موقت',
    caption='جعبهٔ فیزیکی PS5. پشتش پیش‌خرید Vintage Vice City Pack و PEGI 18 موقت را نشان می‌دهد.',
)}

{_story_frame(
    src='/blog-media/gta6-retail-ultimate.webp',
    alt='جعبهٔ Ultimate Edition برای PS5 و Xbox Series X|S کنار نخل',
    caption='رندر Ultimate Edition برای PS5 و Xbox. واترمارک GTA BOOM روش است؛ این عکس قفسهٔ فروشگاه نیست.',
)}

<h2>PEGI 18 روی پوستر موقت است</h2>
<p>روی پوستر رده <strong>PEGI 18</strong> خورده، ولی موقت است. ردهٔ نهایی را خود PEGI جدا اعلام می‌کند. تا آن اعلام نیاید، ۱۸ روی پوستر را سن قطعی بازی حساب نکن.</p>

<h2>پوند مال همان قفسه است</h2>
<p>Smyths پیش‌خرید کد داخل جعبه را <strong>۶۷٫۹۹ پوند</strong> گذاشته و تحویل را از <strong>۱۲ نوامبر</strong> نوشته. این قیمت ویترین بریتانیاست. اگه قیمت ایران را می‌خوای، این پوند را به تومان تبدیل نکن؛ ادیشن و ظرفیت را مشخص کن و همان روز جدول را ببین.</p>
<p>بازی <strong>۱۹ نوامبر ۲۰۲۶</strong> می‌آید. ۱۲ نوامبر تاریخ تحویل همان پیش‌خرید است، نه روز عرضه.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید. این پوستر ادیشن و ظرفیت اکانت ایران را عوض نمی‌کنه.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>می‌شه این پوستر را نشانهٔ شروع پیش‌خرید فیزیکی خارج حساب کرد. مسیر ایران همان است: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_MIAMI_SIGN_SLUG}">تابلوی Vice City روی سقف میامی</a></li>
<li><a href="/blog/{GTA6_ALBUM_SLUG}">لیست آهنگ GTA 6</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'پوستر GTA 6 واقعاً تو فروشگاه بوده؟',
        'آره؛ RockstarINTEL ۲۳ سپتامبر ۲۰۲۶ نوشته پوستر A1 در فروشگاه‌هایی مثل Smyths دیده شده.',
    ),
    (
        'ردهٔ PEGI 18 قطعی است؟',
        'خیر؛ روی پوستر موقت نوشته شده. ردهٔ نهایی را خود PEGI جدا اعلام می‌کند.',
    ),
    (
        '۶۷٫۹۹ پوند قیمت ایران است؟',
        'خیر؛ این پیش‌خرید کد داخل جعبه در Smyths است. قیمت اکانت ایران را همان روز از جدول مقایسه ببین.',
    ),
    (
        '۱۲ نوامبر یعنی بازی همان روز می‌آید؟',
        'خیر؛ ۱۲ نوامبر تاریخ تحویل همان پیش‌خرید بریتانیاست. عرضهٔ بازی ۱۹ نوامبر ۲۰۲۶ است.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_MIAMI_SIGN_SLUG,
        'title': 'Miami put a Welcome to Vice City sign on the Heat arena',
        'title_fa': 'تابلوی Vice City رفت روی سقف سالن Heat میامی',
        'excerpt_fa': (
            'میامی-دید با راکستار قرارداد ۹۷۵ هزار دلاری بسته و ۲۲ سپتامبر '
            'تابلوی Welcome to Vice City را با هلیکوپتر روی Kaseya Center گذاشته.'
        ),
        'cover_image': '/blog-media/gta6-miami-vice-city-sign.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="تابلوی Welcome to Vice City در میامی">
<p class="blog-story-kicker">خبر · GTA 6 · میامی · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">میامی واقعاً یک تابلوی صورتی <strong>Welcome to Vice City</strong> بالا برده. نه روی بیلبورد معمولی؛ روی سقف <strong>Kaseya Center</strong>، همان سالنی که <strong>Miami Heat</strong> آن‌جا بازی می‌کند. شهرستان <strong>Miami-Dade</strong> صاحب سالن است و با <strong>Rockstar</strong> برای <strong>GTA 6</strong> قرارداد تبلیغ بسته. جزئیات را <a href="https://www.miamiherald.com/news/local/community/miami-dade/article317341535.html" rel="noopener noreferrer" target="_blank">میامی هرالد</a> ۲۲ سپتامبر ۲۰۲۶ نوشته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: قرارداد ۹۷۵ هزار دلار، امضای ۱۰ سپتامبر، نصب با هلیکوپتر در ۲۲ سپتامبر، و اعتراض کمیسر و کلانتر. چی هنوز ساخته نشده: دروازهٔ فرودگاه و دریچهٔ خیابان با لوگوی Vice City.</strong></p>

<h2>قرارداد چقدر است؟</h2>
<p>شهردار <strong>Daniella Levine Cava</strong> قرارداد سقف را ۱۰ سپتامبر امضا کرده. دفترش متن را همان ۲۲ سپتامبر عصر بیرون داده؛ هرالد از ۱۱ سپتامبر دنبال سند بوده. رقم قرارداد <strong>۹۷۵ هزار دلار</strong> است. رئیس دفتر شهردار، <strong>Christopher Hudtwalcker</strong>، تو جلسهٔ بودجه گفته این بزرگ‌ترین پدیدهٔ فرهنگی امسال است و شهرستان نمی‌خواسته این پول را از دست بدهد.</p>
<p>شهردار می‌خواهد پول برود برای پارک عقب سالن، زمینی که شهرستان به آن <strong>Parcel B</strong> می‌گوید. کمیسر <strong>Juan Carlos Bermudez</strong> می‌خواهد سهم ادارهٔ کلانتر شود.</p>

<h2>تابلو کی بالا رفت؟</h2>
<p>سه‌شنبه ۲۲ سپتامبر، بعدازظهر، هلیکوپتر حروف را یکی‌یکی روی سقف گذاشت. هرالد نوشته از هوا، روی اسکله، خوب دیده می‌شه. شهر میامی و <strong>Miami Beach</strong> هم با راکستار قرارداد تبلیغ دارند، ولی هیچ‌کدام به اندازهٔ این سقف شلوغ نیست.</p>

{_story_frame(
    src='/blog-media/gta6-miami-vice-city-sign.webp',
    alt='هلیکوپتر حروف Welcome to Vice City را روی سقف Kaseya Center می‌گذارد',
    caption='۲۲ سپتامبر: هلیکوپتر حرف‌ها را روی سقف سالن Heat پایین می‌آورد.',
)}

<h2>چرا عده‌ای حالشان گرفته؟</h2>
<p>اعتراض سر خود تابلو نیست؛ سر این است که شهرستان از بازی‌ای پول درمی‌آورد که توش می‌شود به پلیس شلیک کرد و عابر را زیر ماشین برد. Bermudez این را حدود ساعت یک و نیم بامداد جمعه، ۱۸ سپتامبر، تو جلسهٔ طولانی بودجه گفته. کلانتر <strong>Rosie Cordero-Stutz</strong> و انجمن رؤسای پلیس شهرستان هم همین خط را رفته‌اند: میامی-دید باید با ارزش مردم خودش دیده شود، نه با تصویر جرم یک بازی.</p>
<p>کمیسر <strong>Keon Hardemon</strong>، که سالن در حوزه‌اش است، گفته خشونت انتخاب بازیکن است و این تبلیغ یک پدیدهٔ بازاریابی می‌شه. چند کمیسر هم شاکی‌اند که قرارداد را بدون رأی هیئت امضا کرده‌اند.</p>

<h2>فرودگاه و دریچه هنوز تابلو نیست</h2>
<p>دفتر شهردار یک ارائه چرخانده با ایده‌های دیگر: یک گیت فرودگاه شهرستان بشود Welcome to Vice City، و دریچه‌های خیابان با لوگوی جعلی شهرداری Vice City. هرالد این‌ها را پیشنهاد نوشته، نه کار انجام‌شده.</p>
<p><a href="https://www.forbes.com/sites/brianmazique/2026/09/24/rockstar-just-spent-nearly-1-million-to-turn-miami-into-vice-city/" rel="noopener noreferrer" target="_blank">فوربس</a> ۲۴ سپتامبر نوشته پیشنهاد فرودگاه به‌خاطر خشونت بازی رد شده. هرالد در گزارشی که سند قرارداد را دارد، این رد را نیاورده. تا سند جدا نیاید، فرودگاه را عوض‌شده حساب نکن.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید. این تابلو ادیشن و ظرفیت را عوض نمی‌کنه.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>میامی شده بیلبورد زندهٔ Vice City. مسیر خرید ایران همان است: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_HEAT_SLUG}">Heat بعد از فرار؛ پلیس ولت نمی‌کنه</a></li>
<li><a href="/blog/khabar-gta-6-gameplay-netflix">نگاه تمدیدشده و گیم‌پلی رسمی</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'تابلوی Welcome to Vice City واقعاً نصب شده؟',
        'آره؛ میامی هرالد نوشته ۲۲ سپتامبر ۲۰۲۶ هلیکوپتر حروف را روی سقف Kaseya Center گذاشته. سالن مال شهرستان Miami-Dade و خانهٔ Miami Heat است.',
    ),
    (
        'راکستار برای این سقف چقدر داده؟',
        'قرارداد ۹۷۵ هزار دلار است. شهردار Daniella Levine Cava آن را ۱۰ سپتامبر امضا کرده و متنش ۲۲ سپتامبر منتشر شده.',
    ),
    (
        'کل میامی شده Vice City؟',
        'خیر؛ این یک تابلوی موقت روی سقف یک سالن است. شهر میامی و Miami Beach قرارداد کوچک‌تر دارند، نه اینکه شهر عوض شده باشد.',
    ),
    (
        'فرودگاه میامی هم تابلو خورده؟',
        'خیر؛ گیت فرودگاه و دریچهٔ خیابان فقط تو ارائهٔ دفتر شهردار بوده. فوربس نوشته پیشنهاد فرودگاه رد شده؛ هرالد این رد را در گزارش قرارداد نیاورده.',
    ),
    (
        'پلیس شهرستان موافق بوده؟',
        'خیر؛ کمیسر Bermudez، کلانتر Cordero-Stutz و انجمن رؤسای پلیس شهرستان گفته‌اند نباید از بازی‌ای که خشونت به پلیس را نشان می‌دهد پول دربیاید.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_HEAT_SLUG,
        'title': 'GTA 6 Heat stays after you lose the cops',
        'title_fa': 'بعد از فرار تموم نمی‌شه؛ پلیس ولت نمی‌کنه',
        'excerpt_fa': (
            'راب نلسون به Famitsu گفته تو GTA 6 تعقیب که قطع شد، Heat می‌مونه. '
            'لباس عوض کنی یا اسلحه بیندازی، سوءظن پایین می‌آد.'
        ),
        'cover_image': '/blog-media/gta6-heat-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="سیستم Heat در GTA 6 از مصاحبه فامیتسو">
<p class="blog-story-kicker">خبر · GTA 6 · پلیس · سپتامبر ۲۰۲۶</p>
<p class="blog-lead">تو <strong>GTA 5</strong> معمولاً پلیس را که جا می‌ذاشتی، کار تموم بود. تو <strong>GTA 6</strong> راب نلسون می‌گه پرونده هنوز باز است. نلسون مسئول توسعه <strong>Rockstar North</strong> است؛ حرف‌ها از مصاحبه‌اش با <strong>Famitsu</strong> آمده، ترجمهٔ انگلیسی‌اش روی <a href="https://www.gtavice.net/news/gta-6-famitsus-full-rob-nelson-interview-translated-into-english" rel="noopener noreferrer" target="_blank">GTAVice</a>. اسم این وضعیت را راکستار <strong>Heat</strong> گذاشته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: Heat بعد از فرار می‌ماند، منطقهٔ جست‌وجو دارد، و لباس یا اسلحهٔ گزارش‌شده سوءظن را نگه می‌دارد. چی شایعه است: عدد ستاره، دکمه، یا اینکه Heat تا صبح روی کل نقشه قفل است.</strong></p>

<h2>Heat یعنی چی؟</h2>
<p>مالک ماشین دزدیده‌شده ممکنه به پلیس زنگ بزند. پلیس جای دقیق تو را ندارد، ولی تحقیق را با لباس، قیافه و همان ماشین شروع می‌کند. نلسون همین را Heat صدا می‌کند.</p>
<p>اگه از ماشین پیاده شی، آیکون ماشین می‌رود؛ ولی اگر گزارش گفته باشد اسلحه دستت بوده، هنوز مظنون حساب می‌شوی.</p>

{_story_frame(
    src='/blog-media/gta6-heat-hud.webp',
    alt='رابط شش‌ستاره با آیکون دوربین، شاهد، لباس، قیافه و اسلحه',
    caption='آیکون لباس، قیافه و اسلحه همان چیزهایی است که نلسون گفته گزارش پلیس باهاش می‌ماند. این طرح رابط است، اسکرین رسمی راکستار نیست.',
)}

<h2>چطور سوءظن پایین می‌آد؟</h2>
<p>اسلحهٔ همان سرقت را بیندازی، سوءظن کم می‌شود؛ اسلحه را از دست می‌دهی. لباس و ظاهرت هم تو گزارش باشد، کندن لباس یا عوض کردنش تو فروشگاه یعنی دیگر با گزارش جور درنمی‌آیی.</p>
<p>ماسک هم همین منطق را دارد. نلسون گفته اگه با ماسک گزارش شده باشی، درآوردنش تشخیص پلیس را پایین می‌آورد. بعد اسلحه را جمع می‌کنی، یک ماشین کهنه برمی‌داری که پلیس نمی‌شناسد، و آروم می‌رانی. از ماشین پیاده شوی و لباس عوض نکنی، ممکن است از روی لباس بشناسندت.</p>

{_story_frame(
    src='/blog-media/gta6-heat-mask.webp',
    alt='جیسون با دستمال روی صورت، اسلحه را به سمت دوربین گرفته',
    caption='با ماسک گزارش شده باشی، درآوردنش تشخیص را پایین می‌آورد. فریم گیم‌پلی است.',
)}

<h2>Heat Area</h2>
<p>پلیس منطقه‌ای را می‌گردد که نلسون اسمش را Heat Area گذاشته. تا داخلش باشی Heat پاک نمی‌شود. از منطقه بزنی بیرون، تعقیب‌کننده‌ها می‌روند. باز هم نمی‌شود ول کرد: سوار ماشینی شوی که قبلاً شناسایی شده، ممکن است دوباره ببیننت.</p>
<p>تو Pay ’n’ Spray می‌شود ماشین را تعمیر کرد و رنگ زد تا از Heat دربروی. آنجا عملاً فقط رنگ عوض می‌شود؛ کار مفصل می‌رود تعمیرگاه تیونینگ.</p>

{_story_frame(
    src='/blog-media/gta6-heat-chase.webp',
    alt='لوسیا با سلاح بلند، از سوراخ دیوار یک ساختمون خراب را نگاه می‌کند',
    caption='تا داخل Heat Area باشی، پرونده باز است. فریم گیم‌پلی است، نه نقشهٔ Heat.',
)}

<h2>ماشین کهنه راحت‌تر دزدیده می‌شه</h2>
<p>نلسون گفته دزدی ماشین هم لایه دارد. ماشین ارزون را با ابزار قفل می‌شود باز کرد؛ لوکس معمولاً کلید دیجیتال و ردیاب می‌خواهد. شیشه را بشکنی آلارم می‌زند. مالک که گزارش بدهد، همان Heat شروع می‌شود.</p>

{_story_frame(
    src='/blog-media/gta6-heat-car.webp',
    alt='جیسون کنار ماشین قرمز؛ انتخاب باز کردن قفل یا شکستن شیشه',
    caption='قفل یا شیشه. نلسون گفته شکستن شیشه آلارم را می‌زند. فریم گیم‌پلی است.',
)}

<h2>سرقت آرام، نه فقط تیراندازی</h2>
<p>نلسون یک سرقت فروشگاه را نشان داده: از در پشتی می‌روند که دیده نشوند. در را لگد کنی آلارم می‌زند. ابزار قفل — snap gun — دارند، پس بی‌صدا وارد می‌شوند. دوربین را بزنی کسی نمی‌بیند؛ سیستم امنیتی را خاموش کنی آلارم هم نمی‌زند. پول صندوق را برمی‌داری و می‌روی؛ اگر همین‌طور بروی، کسی نمی‌فهمد آنجا چه شده.</p>
<p>آتش سرکوب هم هست: لازم نیست آدم را بزنی؛ کنارش شلیک می‌کنی تا بترسد یا گیج شود و وقت فرار بگیری. این با داستان یک زوج فراری جور است. جنگ تمام‌عیار می‌توانی بکنی، ولی روی Criminal Profile اثر می‌گذارد و پلیس این بازی سرسخت است.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آید.</p>
</blockquote>

<h2>این یعنی برای خرید چی؟</h2>
<p>Heat ادیشن یا ظرفیت را عوض نمی‌کند. مسیر همان است: ادیشن درست، ظرفیت درست، بعد جدول همان روز.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_WEAPONS_NPC_SLUG}">اسلحه و واکنش مردم شهر</a></li>
<li><a href="/blog/{GTA6_UNLOCK_TIMES_SLUG}">ساعت لانچ دور دنیا یکی نیست</a></li>
<li><a href="/blog/khabar-gta-6-gameplay-netflix">نگاه تمدیدشده و گیم‌پلی رسمی</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'راب نلسون کیست؟',
        'Rob Nelson مسئول توسعه و هم‌رئیس استودیوی Rockstar North است؛ همان استودیوی ادینبورگ که GTA 6 را می‌سازد. روی Max Payne 3 و Red Dead Redemption 2 هم کار کرده. از ۲۰۰۳ در راکستار است.',
    ),
    (
        'این خبر رسمی است یا لیک؟',
        'خیر؛ لیک نیست. مصاحبهٔ Famitsu با نلسون است؛ ترجمهٔ انگلیسی‌اش روی GTAVice.',
    ),
    (
        'بعد از فرار از پلیس، کار تمام است؟',
        'خیر؛ نلسون گفته تعقیب قطع می‌شود ولی Heat می‌ماند تا از منطقه بزنی بیرون، لباس عوض کنی، یا اسلحهٔ گزارش‌شده را بیندازی.',
    ),
    (
        'عوض کردن لباس Heat را پایین می‌آورد؟',
        'آره؛ اگر لباس و ظاهر تو گزارش باشد، عوض کردنش یعنی دیگر با آن گزارش جور درنمی‌آیی.',
    ),
    (
        'می‌شود فروشگاه را بی‌صدا زد؟',
        'آره؛ نلسون در پشتی، ابزار قفل، دوربین و آلارم را نشان داده؛ اگر آروم بروی ممکن است کسی نفهمد.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدر است؟',
        'ادیشن و ظرفیت را مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': DAWNWALKER_MILLION_SLUG,
        'title': 'Dawnwalker sold a million; studio hiring sequel writer',
        'title_fa': 'Dawnwalker زد یک میلیون؛ نویسنده برای بعدی',
        'excerpt_fa': (
            'The Blood of Dawnwalker چند روز بعد از عرضه از یک میلیون نسخه رد شد. Rebel Wolves داره برای فصل بعد نویسنده ارشد می\u200cگیره؛ تاریخ سیکوئل نیومده.'
        ),
        'cover_image': '/media/blog/cover-8bac9efbd3-839259998f.webp',
        'game_ids': ['ps-the-blood-of-dawnwalker'],
        'body_fa': """
<section class="blog-story" aria-label="فروش Dawnwalker و استخدام سیکوئل">
<p class="blog-story-kicker">خبر · Dawnwalker · سپتامبر ۲۰۲۶</p>
<p class="blog-lead"><strong>The Blood of Dawnwalker</strong> ۳ سپتامبر اومد. تا ۵ سپتامبر استودیو <strong>Rebel Wolves</strong> گفت فروش از یک میلیون نسخه رد شده. <a href="https://www.gamesradar.com/games/action-rpg/the-blood-of-dawnwalker-studio-is-hiring-for-a-sequel-after-selling-1-million-copies-in-3-days-were-not-resting-on-our-laurels/" rel="noopener noreferrer" target="_blank">GamesRadar</a> نوشته همین استودیو الان دنبال نویسنده ارشد برای فصل بعده.</p>

<p class="blog-story-punch"><strong>این استخدامه، نه تریلر سیکوئل و نه تاریخ عرضه بازی دوم. آگهی شغل داستان قسمت بعد رو لو نداده.</strong></p>

<h2>چی قطعیه؟</h2>
<p>مدیر روایت تو LinkedIn نوشته روی برگ برنده‌ها نمی‌شینن و دنبال نویسنده ارشدن. کارگردان بازی از قبل گفته این یک saga است؛ انتخاب سیو آخر قراره بره قسمت بعد.</p>
<p>GamesRadar همین نقل رو آورده. جمله انگلیسی رو اینجا کپی نمی‌کنیم.</p>

<p class="blog-story-punch"><strong>چی شایعه است: سال عرضه سیکوئل، اسم بازی دوم، یا اینکه همین هفته ساخت شروع شده. از آگهی شغل این‌ها درنمیاد.</strong></p>

<h2>برای خرید چی؟</h2>
<p>فروش خوب ادیشن یا ظرفیت رو عوض نمی‌کنه. اگه می‌خوای الان بازی کنی، جدول همان روز رو ببین.</p>
<ul>
<li><a href="/blog/barrasi-the-blood-of-dawnwalker">نقد The Blood of Dawnwalker</a></li>
<li><a href="/game/ps-the-blood-of-dawnwalker">جدول قیمت اکانت قانونی Dawnwalker</a></li>
</ul>
<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-the-blood-of-dawnwalker">مقایسه قیمت اکانت The Blood of Dawnwalker</a></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>Dawnwalker یک میلیون فروخته؟</summary><div class="blog-faq-a"><p>آره؛ استودیو تا ۵ سپتامبر گفته فروش از یک میلیون نسخه رد شده. GamesRadar همین رو نوشته.</p></div></details>
<details class="blog-faq-item"><summary>سیکوئل تاریخ خورده؟</summary><div class="blog-faq-a"><p>خیر؛ فقط آگهی نویسنده ارشد برای فصل بعد است. سال و اسم بازی دوم اعلام نشده.</p></div></details>
<details class="blog-faq-item"><summary>انتخاب‌های این قسمت می‌ره بعدی؟</summary><div class="blog-faq-a"><p>آره؛ کارگردان از قبل گفته saga است و سیو آخر باهات می‌ره. جزئیات سیستم رو از آگهی شغل درنیار.</p></div></details>
</section>

""".strip(),
    },
    {
        'slug': BF6_RAPID_ROYALE_SLUG,
        'title': 'Battlefield 6 Rapid Royale copies Warzone Resurgence',
        'title_fa': 'Battlefield 6 مود سریع Redsec می\u200cآره',
        'excerpt_fa': (
            'Battlefield 6 تو Redsec مود Rapid Royale می\u200cآره؛ استودیو گفته نسخه سریع و کوچک Resurgence وارزون است. تاریخ فصل پنج هنوز نیومده.'
        ),
        'cover_image': '/media/blog/cover-e4893b442e-14d396a11d.webp',
        'game_ids': ['ps-battlefield-6'],
        'body_fa': """
<section class="blog-story" aria-label="مود تازه Battlefield 6">
<p class="blog-story-kicker">خبر · Battlefield 6 · Redsec · سپتامبر ۲۰۲۶</p>
<p class="blog-lead"><strong>Battlefield 6</strong> تو حالت بتل‌رویال <strong>Redsec</strong> یه مود تازه می‌آره. اسمش Rapid Royaleـه. <a href="https://www.eurogamer.net/battlefield-6-redsec-warzone-resurgence-rapid-royale" rel="noopener noreferrer" target="_blank">Eurogamer</a> نوشته استودیو این رو نسخه Resurgence وارزون می‌دونه: نقشه کوچک‌تر، دایره سریع‌تر، مسابقه کوتاه‌تر.</p>

<p class="blog-story-punch"><strong>تاریخ فصل پنج قطعی نیست. فقط گفتن زمستان ۲۰۲۶. این مود با همان فصل می‌آد، نه فردا صبح.</strong></p>

<h2>این مود چیه؟</h2>
<p>تعداد بازیکن کمتره، نقشه از بتل‌رویال اصلی کوچک‌تره، و بعد مرگ می‌شه برگشت. برای همین درگیری زودتر جمع می‌شه.</p>
<p>تا فصل پنج برسه، مرحله آخر فصل چهار از ۱۵ سپتامبر شروع می‌شه و چت نزدیک رو اول تو بتل‌رویال می‌آره؛ قول دادن بعداً بره مولتی‌پلیر.</p>

<p class="blog-story-punch"><strong>چی قطعیه: اسم مود، شکل سریع، و اینکه با فصل پنج می‌آد. چی شایعه است: تاریخ روز عرضه فصل پنج و سه نقشه جدید با اسم.</strong></p>

<h2>فصل چهار چی آورد؟</h2>
<p>نبرد دریایی، نقشه بزرگ، همکاری Top Gun، بازسازی Wake Island و حالت ناو. Eurogamer همین‌ها رو برای زمینه فصل پنج تکرار کرده؛ خبر تازه همان Rapid Royaleـه.</p>

<h2>برای خرید چی؟</h2>
<p>این مود ادیشن رو عوض نمی‌کنه. اگه اکانت قانونی می‌خوای، جدول همان روز رو ببین.</p>
<ul>
<li><a href="/blog/gheymat-account-battlefield-6">راهنمای قیمت Battlefield 6</a></li>
<li><a href="/game/ps-battlefield-6">جدول مقایسه قیمت اکانت قانونی Battlefield 6</a></li>
</ul>
<p class="blog-cta"><a class="blog-cta-link" href="/game/ps-battlefield-6">مقایسه قیمت اکانت Battlefield 6</a></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>تاریخ فصل پنج Battlefield 6 قطعیه؟</summary><div class="blog-faq-a"><p>خیر؛ Eurogamer نوشته فقط زمستان ۲۰۲۶ گفته‌ن. روز دقیق نیومده.</p></div></details>
<details class="blog-faq-item"><summary>Rapid Royale همون Resurgence وارزونه؟</summary><div class="blog-faq-a"><p>آره؛ استودیو گفته نسخه Redsec از همان ایده است: نقشه کوچک، سرعت بالا، برگشت بعد مرگ.</p></div></details>
<details class="blog-faq-item"><summary>از ۱۵ سپتامبر این مود می‌آد؟</summary><div class="blog-faq-a"><p>خیر؛ ۱۵ سپتامبر مرحله آخر فصل چهار و چت نزدیکـه. Rapid Royale مال فصل پنجه.</p></div></details>
</section>

""".strip(),
    },
    {
        'slug': GTA6_PRELOAD_PRICE_SLUG,
        'title': 'GTA 6 pre-load, price and the code-in-box edition',
        'title_fa': 'GTA 6: پیش‌لود ۱۲ نوامبر، قیمت ۷۹٫۹۹ دلار، کد داخل جعبه',
        'excerpt_fa': (
            'Game Informer نوشته GTA 6 روز ۱۹ نوامبر می‌آد و پیش‌لود از ۱۲ نوامبر باز می‌شه. '
            'Standard ۷۹٫۹۹ دلار، Ultimate ۹۹٫۹۹ دلار، و جعبهٔ فیزیکی فقط کد دانلود داره.'
        ),
        'cover_image': '/blog-media/gta6-official-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="تاریخ، پیش‌لود و قیمت GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · پیش‌لود و قیمت · اکتبر ۲۰۲۶</p>
<p class="blog-lead">یک ماه و نیم به <strong>GTA 6</strong> مونده و سه عدد باید یادت بمونه: <strong>۱۹ نوامبر</strong> روز عرضه، <strong>۱۲ نوامبر</strong> شروع پیش‌لود و <strong>۷۹٫۹۹ دلار</strong> قیمت Standard. <a href="https://gameinformer.com/2026/06/24/grand-theft-auto-vi-price-and-ultimate-edition-revealed-physical-version-will-not" rel="noopener noreferrer" target="_blank">Game Informer</a> این‌ها رو ۲۴ ژوئن نوشته و راکستار بعدتر هم تاریخ را عوض نکرده.</p>

<p class="blog-story-punch"><strong>چی قطعیه: عرضه ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S، پیش‌لود از ۱۲ نوامبر، Standard ۷۹٫۹۹ و Ultimate ۹۹٫۹۹ دلار، و نسخهٔ فیزیکی بدون دیسک. چی هنوز نیومده: تاریخ PC.</strong></p>

<h2>دو ادیشن، دو قیمت</h2>
<p>پیش‌خرید ۲۵ ژوئن باز شد و فقط دو ادیشن داره. <strong>Standard</strong> می‌شه ۷۹٫۹۹ دلار. <strong>Ultimate</strong> می‌شه ۹۹٫۹۹ دلار و راکستار گفته مجموعه‌ای از ماشین، اسلحه و لباس ویژه داره که تو بخش‌های مختلف داستان Jason و Lucia پخش شده.</p>
<p>پیش‌خرید هر دو ادیشن بستهٔ <strong>Vintage Vice City</strong> رو هم می‌ده؛ لباس‌های دههٔ هشتادی برای Jason و Lucia.</p>

{_story_frame(
    src='/blog-media/gta6-official-cover.webp',
    alt='کاور رسمی هنری GTA 6 با Jason و Lucia و لوگوی Grand Theft Auto VI',
    caption='کاور رسمی GTA 6 از راکستار. عرضه ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است.',
)}

{_story_frame(
    src='/blog-media/gta6-vintage-pack.webp',
    alt='لباس‌های Vintage Vice City Pack برای Jason و Lucia',
    caption='بستهٔ Vintage Vice City؛ پاداش پیش‌خرید هر دو ادیشن.',
)}

{_story_frame(
    src='/blog-media/gta6-ultimate-style.webp',
    alt='آیتم‌های استایل Vice City در Ultimate Edition',
    caption='نمونه‌ای از محتوای Ultimate Edition؛ لباس و استایل Vice City.',
)}

<h2>پیش‌لود از ۱۲ نوامبر</h2>
<p>کسی که نسخهٔ دیجیتال رو پیش‌خرید کرده، از ۱۲ نوامبر می‌تونه بازی رو دانلود کنه. یعنی یک هفته قبل از عرضه. روز ۱۹ فقط باید دکمهٔ پخش رو بزنی.</p>
<h2>جعبهٔ فیزیکی دیسک نداره</h2>
<p>این بخش برای خیلی‌ها غافلگیری بود. نسخهٔ فیزیکی GTA 6 داخل جعبه فقط یه کد دانلود داره، نه دیسک. همان کد هم از ۱۲ نوامبر پیش‌لود رو باز می‌کنه.</p>

<h2>PC نیست</h2>
<p>فعلاً فقط PS5 و Xbox Series X|S. برای PC راکستار هیچ تاریخی نداده. جزئیاتش تو <a href="/blog/{GTA6_PC_STREAM_SLUG}">خبر PC و استریم Xbox</a> هست.</p>

<blockquote class="blog-story-pull">
<p>برای PS5 و Xbox Series X|S عرضه ۱۹ نوامبر ۲۰۲۶ است و پیش‌لود دیجیتال از ۱۲ نوامبر شروع می‌شه. PC همزمان نمی‌آد.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>قیمت دلاری بالا مال فروشگاه رسمیه. قیمت اکانت قانونی ایران رو همان روز از جدول مقایسه ببین؛ ادیشن و ظرفیت رو مشخص کن.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_POSTER_SLUG}">پوستر GTA 6 رفت روی دیوار فروشگاه</a></li>
<li><a href="/blog/{GTA6_UNLOCK_TIMES_SLUG}">ساعت باز شدن GTA 6 دور دنیا</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'GTA 6 همان ۱۹ نوامبر می‌آد؟',
        'آره؛ راکستار تو بیانیهٔ ۲۶ اوت هم همان ۱۹ نوامبر ۲۰۲۶ رو تأیید کرد.',
    ),
    (
        'پیش‌لود از ۱۲ نوامبر شروع می‌شه؟',
        'آره؛ پیش‌خرید دیجیتال و کد داخل جعبهٔ فیزیکی هر دو از ۱۲ نوامبر پیش‌لود دارن.',
    ),
    (
        'نسخهٔ فیزیکی دیسک داره؟',
        'خیر؛ Game Informer نوشته داخل جعبه فقط کد دانلوده.',
    ),
    (
        'قیمت Standard ۷۹٫۹۹ دلاره؟',
        'آره؛ Standard ۷۹٫۹۹ و Ultimate ۹۹٫۹۹ دلاره. این قیمت فروشگاه رسمیه، نه اکانت قانونی ایران.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدره؟',
        'ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PC_STREAM_SLUG,
        'title': 'GTA 6 is not coming to PC and Xbox streaming is not exclusive',
        'title_fa': 'GTA 6 روی PC نمیاد؛ استریم Xbox هم انحصاری نیست',
        'excerpt_fa': (
            'Matthew Ball از Xbox گفته GTA 6 استریم انحصاری نمی‌گیره و روی PC هم استریم نمی‌شه. '
            'راکستار هنوز برای PC تاریخی نداده.'
        ),
        'cover_image': '/blog-media/gta6-jason-lucia-chase.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="GTA 6 روی PC و استریم Xbox">
<p class="blog-story-kicker">خبر · GTA 6 · PC و استریم · اکتبر ۲۰۲۶</p>
<p class="blog-lead">اگه شنیدی <strong>GTA 6</strong> با استریم Xbox روی PC هم می‌آد، این‌طور نیست. <strong>Matthew Ball</strong> از Xbox ۷ اکتبر گفت بازی نه استریم انحصاری می‌گیره و نه روی PC استریم می‌شه. <a href="https://screenrant.com/gta-6-pc-release-official-update-no-streaming/" rel="noopener noreferrer" target="_blank">ScreenRant</a> این رو از گزارش IXBT Games آورده.</p>

<p class="blog-story-punch"><strong>چی قطعیه: عرضه روی Xbox ۱۹ نوامبر، استریم انحصاری نیست، استریم روی PC هم نیست. چی نیومده: هر تاریخ یا اعلامی از راکستار برای نسخهٔ PC.</strong></p>

<h2>چی شده بود؟</h2>
<p>گزارشی نوشت مایکروسافت حق انحصاری استریم GTA 6 رو گرفته، حتی برای پخش روی PC. اگه درست بود، PCی‌ها می‌تونستن از راه Xbox Cloud Gaming بازی کنن. Ball گفت این گزارش‌ها اشتباه بوده و The Verge هم متنش رو اصلاح کرد.</p>

<h2>حرف Matthew Ball</h2>
<p>ترجمهٔ پیامش این‌طوره: از این‌همه علاقه به GTA VI و Xbox خوشحالیم، ولی چند گزارش اشتباه هم درست شد. منتظریم GTA VI ۱۹ نوامبر روی Xbox بیاد؛ فقط بازی استریم انحصاری نمی‌شه و روی PC هم استریم نمی‌شه.</p>

{_story_frame(
    src='/blog-media/gta6-jason-lucia-chase.webp',
    alt='Jason و Lucia وسط تعقیب پلیس در GTA 6',
    caption='اسکرین‌شات رسمی راکستار. بازی ۱۹ نوامبر روی PS5 و Xbox Series X|S می‌آد، نه PC.',
)}

{_story_frame(
    src='/blog-media/gta6-vice-city-night.webp',
    alt='نمای شبانه Vice City در GTA 6',
    caption='Vice City؛ یکی از مناطق Leonida در اسکرین‌شات‌های رسمی راکستار.',
)}

<h2>PC کی می‌آد؟</h2>
<p>راکستار تا ۷ اکتبر درباره PC هیچ‌چیز نگفته. ScreenRant یادآوری کرده GTA V نوزده ماه بعد از کنسول رسید PC و Red Dead Redemption 2 سیزده ماه بعد. حدس خودش هم اینه که تا حداقل یک سال خبری نمی‌شه.</p>
<p>از آن طرف Take-Two تو جلسهٔ سهام‌داران گفته استراتژی شرکت اینه که روی هر پلتفرمی که مخاطب معنادار داره بیاد و PC برای شرکت مهم‌تر هم شده. این وعده نیست؛ فقط نشون می‌ده در رو نبسته‌ن.</p>

<blockquote class="blog-story-pull">
<p>PC تاریخ نداره. اگه می‌خوای روز اول بازی کنی، مسیرش PS5 یا Xbox Series X|S است.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>پس برای ۱۹ نوامبر کنسول می‌خوای. ادیشن و ظرفیت اکانت قانونی رو از جدول همان روز ببین.</p>
<ul>
<li><a href="/blog/{GTA6_PRELOAD_PRICE_SLUG}">پیش‌لود ۱۲ نوامبر، قیمت و کد داخل جعبه</a></li>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'GTA 6 روز اول روی PC می‌آد؟',
        'خیر؛ بازی ۱۹ نوامبر فقط روی PS5 و Xbox Series X|S عرضه می‌شه و برای PC تاریخی اعلام نشده.',
    ),
    (
        'Xbox استریم انحصاری GTA 6 رو گرفته؟',
        'خیر؛ Matthew Ball ۷ اکتبر گفت بازی استریم انحصاری نمی‌شه.',
    ),
    (
        'با Xbox Cloud می‌شه روی PC بازی کرد؟',
        'خیر؛ Ball گفته GTA 6 روی PC استریم نمی‌شه.',
    ),
    (
        'راکستار برای PC تاریخی داده؟',
        'خیر؛ تا ۷ اکتبر ۲۰۲۶ راکستار درباره نسخهٔ PC چیزی اعلام نکرده.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدره؟',
        'ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_LOVE_MAGAZINE_SLUG,
        'title': 'Rockstar tells LOVE Magazine about Jason and Lucia',
        'title_fa': 'راکستار از Jason و Lucia گفت؛ رؤیای آمریکایی‌شون کوچیکه',
        'excerpt_fa': (
            'مصاحبهٔ LOVE Magazine با نویسنده‌ها و مدیرهای راکستار: Lucia موتور رابطه است، '
            'Jason ترمز، و Raul مربی‌شونه. رؤیای این دو نفر یه خونه و وام صفر است.'
        ),
        'cover_image': '/blog-media/gta6-jason-lucia-sunset.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="مصاحبه LOVE Magazine دربارهٔ Jason و Lucia">
<p class="blog-story-kicker">خبر · GTA 6 · شخصیت‌ها · اکتبر ۲۰۲۶</p>
<p class="blog-lead">راکستار برای شماره ۲۷ مجلهٔ مد و فرهنگ <strong>LOVE</strong> درباره <strong>GTA 6</strong> حرف زده، نه رسانهٔ گیمینگ. <a href="https://www.gtavice.net/news/love-magazine-new-gta-6-details-on-jason-lucia-raul-npcs-satire-and-the-making-of-leonida" rel="noopener noreferrer" target="_blank">GTAVice</a> نوشته Rob Nelson، Aaron Garbut، Rupert Humphries و چند نویسنده و مدیر هنری راکستار تو این مصاحبه حرف زدن؛ شماره ۵ اکتبر منتشر شد.</p>

<p class="blog-story-punch"><strong>جمع‌بندی در یک خط: Lucia موتور رابطه است، Jason ترمزش، و رؤیای آمریکایی‌شون یه خونه و وام صفره، نه امپراتوری.</strong></p>

<h2>رؤیای آمریکایی چقدر کوچیک شده</h2>
<p>Rupert Humphries، مدیر ارشد روایت راکستار، گفته شاید رؤیای آمریکایی امروز متواضع‌تره: یه خونه برای خانواده و وام‌های پرداخت‌شده، به‌جای موفقیت وحشی. اضافه کرده برای آدم معمولی همین هم شاید به همان اندازه دور از دسترس باشه.</p>
<p>پس Jason و Lucia دنبال پول بی‌انتها نیستن. دنبال یه زندگی آروم‌ترن که دستشون بهش نمی‌رسه.</p>

{_story_frame(
    src='/blog-media/gta6-jason-lucia-sunset.webp',
    alt='Jason و Lucia در غروب؛ اسکرین‌شات رسمی GTA 6',
    caption='اسکرین‌شات رسمی راکستار از Jason و Lucia.',
)}

{_story_frame(
    src='/blog-media/gta6-jason-lucia-quiet.webp',
    alt='لحظهٔ آروم Jason و Lucia کنار هم در GTA 6',
    caption='یک قاب آروم‌تر از همان دو نفر؛ منبع رسمی راکستار.',
)}

<h2>Lucia و Jason چه‌جوری کنار هم کار می‌کنن</h2>
<p>LOVE گفته Lucia موتوره و Jason ترمز. Humphries تقریباً موافق بوده و گفته نویسنده‌ها از اول می‌خواستن این دو نفر همدیگه رو هل بدن و عقب بکشن. Lucia باید کسی باشه که زندگی بهتر می‌خواد و مانع جلوش رو نمی‌گیره.</p>
<p>Elizabeth Gauvey-Kern هم گفته بازیگر Lucia روی شخصیت اثر گذاشته. Alexa D'Agostino گفته شهر زادگاه Lucia، Liberty City است و برای نوشتنش از زنانی که می‌شناخته، مخصوصاً مادرش، الهام گرفته. هدف این بوده که Lucia کنار Arthur Morgan و Niko Bellic بایسته.</p>
<p>برای Jason، Humphries گفته شرایط مالی‌اش مهمه تا بفهمی چرا سراغ جرم جدی می‌ره. ولی راکستار نمی‌خواد جواب اخلاقی قطعی بده؛ معلوم نیست مجبور بوده یا فقط «جور دیگه‌ای ساخته شده».</p>

<h2>Raul کیه</h2>
<p>Jason و Lucia جوون و کم‌تجربه‌ان. اما بازیکن GTA سرقت‌های بزرگ می‌خواد. راکستار Raul Bautista رو ساخته تا مربی باشه؛ کسی که این دو رو وارد نقشه‌های بزرگ می‌کنه و حس «Miami-cool» رو مثل خود Vice City به بازی می‌ده.</p>

<h2>هیچ‌کس کومپارس نیست</h2>
<p>این بخش برای دنیای باز مهمه. راکستار یه تیم نویسندهٔ مخصوص گفتگوی عابرها تو لس‌آنجلس ساخته. James Horton گفته: «تو این بازی پس‌زمینه وجود نداره؛ فقط پیش‌زمینه‌ای هست که الان بهش توجه نمی‌کنی.»</p>
<p>هدف اینه که اگه وسط خیابان شلوغ بایستی و به یه گفتگو گوش بدی، هنوز باورپذیر باشه. تو همین مصاحبه اسم چند منطقهٔ بازی هم اومده: Vice City، Leonida Keys، Grass Rivers، Port Gellhorn، Ambrosia و Mount Kalaga.</p>

<h2>سیاست و طنز</h2>
<p>سیاست تو GTA 6 هست، ولی سراغ سیاستمدار واقعی نمی‌ره. Humphries گفته ممکنه تابلوی انتخابات، تماس تبلیغاتی یا برنامهٔ رادیویی ببینی و بشنوی، نه لزوماً ماموریت. طنز هم قرار نیست دنبال ترند روز بره، چون بازی سال‌ها ساخته شده.</p>

<blockquote class="blog-story-pull">
<p>تاریخ عرضه همان <strong>۱۹ نوامبر ۲۰۲۶</strong> روی PS5 و Xbox Series X|S است. PC همزمان نمی‌آد. این مصاحبه ادیشن و ظرفیت اکانت ایران رو عوض نمی‌کنه.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>این مصاحبه خرید رو عوض نمی‌کنه؛ فقط داستان و دنیای باز رو روشن‌تر می‌کنه. ادیشن و ظرفیت رو از جدول همان روز ببین.</p>
<ul>
<li><a href="/landing/gta6">لندینگ جی‌تی‌ای ۶ — تاریخ، ادیشن، لوسیا</a></li>
<li><a href="/blog/{GTA6_WEAPONS_NPC_SLUG}">اسلحه از جیب نامرئی درنمیاد؛ NPCها می‌بینن</a></li>
<li><a href="/blog/{GTA6_HEAT_SLUG}">Heat بعد از فرار؛ پلیس ولت نمی‌کنه</a></li>
<li><a href="/blog/gheymat-account-gta-6">مقاله کمپین — از تاریخ تا قیمت</a></li>
<li><a href="/game/ps-gta6">جدول مقایسه قیمت اکانت قانونی GTA 6</a></li>
</ul>
{_cta('ps-gta6', 'مقایسه قیمت اکانت GTA 6')}
</section>

{_faq_html([
    (
        'Lucia تو GTA 6 اهل Liberty City است؟',
        "آره؛ Alexa D'Agostino تو مصاحبهٔ LOVE گفته زادگاه Lucia، Liberty City است.",
    ),
    (
        'Jason و Lucia دنبال پول زیادن؟',
        'خیر؛ Humphries گفته رؤیای آمریکایی امروز متواضع‌تره: یه خونه برای خانواده و وام‌های پرداخت‌شده.',
    ),
    (
        'Raul دشمن اون دو نفره؟',
        'خیر؛ راکستار Raul Bautista رو مربی ساخته تا Jason و Lucia رو وارد سرقت‌های بزرگ کنه.',
    ),
    (
        'GTA 6 سیاستمدار واقعی رو دست می‌اندازه؟',
        'خیر؛ Humphries گفته راکستار دنبال بازسازی سیاستمدارهای مشخص نیست، ولی تو دنیا تابلو، رادیو و تماس تبلیغاتی سیاسی هست.',
    ),
    (
        'قیمت اکانت قانونی GTA 6 چقدره؟',
        'ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': FC27_REVIEWS_SLUG,
        'title': 'FC 27 scores 75 on Metacritic as users push back',
        'title_fa': 'FC 27 نمرهٔ ۷۵ گرفت؛ منتقدها راضی، کاربرها نه',
        'excerpt_fa': (
            'متاکریتیک ۷۵ از ۵۸ نقد داده، اما نمرهٔ کاربرها ۲٫۳ است و ۸۰٪ منفی. '
            'ایراد اصلی: The Grounds کم‌عمق، باگ و مونتایزیشن.'
        ),
        'cover_image': '/blog-media/fc27-standard-keyart.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': f"""
<section class="blog-story" aria-label="امتیاز و نقد FC 27">
<p class="blog-story-kicker">خبر · FC 27 · نقد و امتیاز · اکتبر ۲۰۲۶</p>
<p class="blog-lead">فیفا ۲۷ دو روی متفاوت داره. منتقدها <strong>FC 27</strong> رو خوب می‌دونن و <a href="https://www.metacritic.com/game/ea-sports-fc-27/" rel="noopener noreferrer" target="_blank">متاکریتیک</a> امتیازش رو <strong>۷۵</strong> از ۵۸ نقد گذاشته. کاربرها ولی <strong>۲٫۳ از ۱۰</strong> دادن و ۸۰٪ از ۱۷۹ رای منفیه.</p>

<p class="blog-story-punch"><strong>چی قطعیه: Metascore ۷۵ و نمرهٔ کاربر ۲٫۳ تو متاکریتیک تا ۷ اکتبر. چی تخمینه: عدد فروش و بازیکن Steam، چون از سایت Raijin می‌آد، نه از EA.</strong></p>

<h2>منتقدها چی می‌گن؟</h2>
<p>از ۵۸ نقد، ۳۷ مثبت، ۲۰ مخلوط و فقط یکی منفیه. Destructoid ۹۰ داده و نوشته بازی به خواستهٔ جامعه گوش کرده؛ مهارت جلو اومده. Daily Star و Saudi Gamer هر دو ۸۰ دادن.</p>
<p>نقدهای مثبت گیم‌پلی کندتر و دفاع دستی، بازگشت Liga MX و بهتر شدن Ultimate Team رو می‌ستایند. FUT Gallery هم یکی از نکته‌های خوبشه.</p>

{_story_frame(
    src='/blog-media/fc27-standard-keyart.webp',
    alt='کی‌آرت رسمی Standard Edition فیفا ۲۷',
    caption='کی‌آرت رسمی EA Sports FC 27؛ منبع EA.',
)}

{_story_frame(
    src='/blog-media/fc27-fut-gallery.webp',
    alt='FUT Gallery در FC 27',
    caption='FUT Gallery؛ یکی از بخش‌هایی که چند منتقد ستودن.',
)}

<h2>ایراد اصلی کجاست؟</h2>
<p><strong>The Grounds</strong> قرار بود جذاب‌ترین چیز امسال باشه، ولی چند منتقد گفتن کم‌عمقه و نیمه‌کاره. Vandal هم از باگ‌های قدیمی، بی‌توجهی به تجربهٔ تک‌نفره و متای رقابتی بیش از حد آرکید نوشته.</p>
<p>Radio Times تندتره: نوشته EA به‌جای تغییر واقعی گیم‌پلی، دنبال درآمد بیشتره. یکی از نقدها هم بازی رو بیشتر «FC 26.5» دونسته تا نسخهٔ جدید.</p>

{_story_frame(
    src='/blog-media/fc27-grounds-bucketball.webp',
    alt='مود The Grounds و Bucketball در FC 27',
    caption='The Grounds؛ اسکرین‌شات رسمی EA. منتقدها درباره‌اش اختلاف نظر دارن.',
)}

<h2>کاربرها چرا عصبی‌ان؟</h2>
<p>نمرهٔ کاربر ۲٫۳ از ۱۰ با ۱۴۳ رای منفی از ۱۷۹ رای. یه کاربر نوشته انگار فقط عدد ۷ اسم بازی عوض شده؛ یکی دیگه بازی رو بهترین فیفا چند سال اخیر دونسته. اختلاف نظر واقعی هست.</p>
<p>Steam هم چندان بهتر نیست: Raijin ۵۲٪ نظر مثبت از ۷٬۶۶۷ نظر نوشته، اوج هم‌زمان ۹۶ هزار نفر و الان حدود ۲۲ هزار نفر. فروش Steam رو هم حدود ۱٫۵ میلیون نسخه تخمین زده؛ تخمینه، نه آمار رسمی EA.</p>

<blockquote class="blog-story-pull">
<p>FC 27 از ۲۵ سپتامبر ۲۰۲۶ روی PS5، PS4، Xbox Series X|S، Xbox One، PC و Switch عرضه شده؛ ارلی‌اکسس Ultimate ۱۸ سپتامبر بود.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>اگه بیشتر Ultimate Team و Clubs بازی می‌کنی، نقدها مثبت‌ترن. اگه Career و تک‌نفره می‌خوای، ایراد بیشتر می‌شه. ادیشن و ظرفیت اکانت قانونی رو از جدول همان روز ببین.</p>
<ul>
<li><a href="/guides/fc-27">راهنمای فیفا ۲۷</a></li>
<li><a href="/blog/{FC27_UPDATE_SLUG}">آپدیت v1.0.4 و فصل دوم</a></li>
<li><a href="/blog/{FC27_EARLY_ACCESS_SLUG}">ارلی‌اکسس ۱۸ سپتامبر</a></li>
<li><a href="/blog/gheymat-account-fc-27">راهنمای خرید FC 27</a></li>
<li><a href="/game/ps-ea-fc-27">جدول مقایسه قیمت اکانت قانونی FC 27</a></li>
</ul>
{_cta('ps-ea-fc-27', 'مقایسه قیمت اکانت FC 27')}
</section>

{_faq_html([
    (
        'امتیاز متاکریتیک FC 27 بالای ۷۰ است؟',
        'آره؛ متاکریتیک تا ۷ اکتبر ۷۵ از ۵۸ نقد داده.',
    ),
    (
        'کاربرها هم از FC 27 راضی‌ان؟',
        'خیر؛ نمرهٔ کاربر متاکریتیک ۲٫۳ از ۱۰ است و ۸۰٪ از ۱۷۹ رای منفیه.',
    ),
    (
        'The Grounds نقد خوبی گرفته؟',
        'خیر؛ چند منتقد نوشتن کم‌عمقه و نیمه‌کاره. بعضی‌ها هم گفتن برای وقت‌گذرونی خوبه.',
    ),
    (
        'فروش Steam رسمی اعلام شده؟',
        'خیر؛ ۱٫۵ میلیون نسخه تخمین سایت Raijin است، نه آمار EA.',
    ),
    (
        'قیمت اکانت قانونی FC 27 چقدره؟',
        'ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': FC27_UPDATE_SLUG,
        'title': 'FC 27 update v1.0.4 and what Season 2 brings',
        'title_fa': 'آپدیت v1.0.4 فیفا ۲۷ اومد؛ فصل دوم ۲۲ اکتبر شروع می‌شه',
        'excerpt_fa': (
            'EA ۷ اکتبر v1.0.4 رو داد؛ بدون تغییر بالانس، فقط باگ Ultimate Team و Career و The Grounds. '
            'فصل اول ۲۲ اکتبر تموم می‌شه و فصل دوم تا ۳ دسامبر می‌آد.'
        ),
        'cover_image': '/blog-media/fc27-title-update.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': f"""
<section class="blog-story" aria-label="آپدیت v1.0.4 فیفا ۲۷">
<p class="blog-story-kicker">خبر · FC 27 · آپدیت · اکتبر ۲۰۲۶</p>
<p class="blog-lead">EA روز ۷ اکتبر آپدیت <strong>v1.0.4</strong> رو برای <strong>FC 27</strong> داد. <a href="https://www.ea.com/cs/games/ea-sports-fc/fc-27/news/fc27-title-update-v1-0-4" rel="noopener noreferrer" target="_blank">یادداشت EA</a> صریح نوشته هیچ تغییر بالانس و تنظیم گیم‌پلی تو این آپدیت نیست؛ فقط باگ‌گیری.</p>

<p class="blog-story-punch"><strong>چی قطعیه: v1.0.4 روز ۷ اکتبر اومده، بدون تغییر بالانس، و فصل اول ۲۲ اکتبر تموم می‌شه. چی هنوز باز مونده: چند باگ The Grounds که EA ۲ اکتبر گفته داره بررسی می‌کنه.</strong></p>

{_story_frame(
    src='/blog-media/fc27-title-update.webp',
    alt='بنر رسمی Title Update v1.0.4 فیفا ۲۷',
    caption='بنر رسمی EA برای Title Update v1.0.4.',
)}

<h2>چی درست شد؟</h2>
<p><strong>Ultimate Team:</strong> خطای Service Unavailable بعد از تموم شدن بازی FUT رفع شد و بعضی کارت‌های پایه دیگه جلوهٔ هولوگرامی اشتباه نشون نمی‌دن.</p>
<p><strong>The Grounds:</strong> لودینگی که بعد از دیدن باشگاه فعال از پروفایل بازیکن گیر می‌کرد و نیاز به ری‌استارت داشت درست شد. جریان رابط بعد از بازی هم اصلاح شد.</p>
<p><strong>Career Mode:</strong> تعداد بازیکن‌های High OVR و High Potential تو حالت مربی کمتر ساخته می‌شه. اگه تو مذاکره مبلغی خیلی بالاتر از خواست باشگاه بدی، دیگه فوراً قبول نمی‌شه. امضای بازیکن آزاد وقتی بازار بسته است درست شد و فصل Liga MX هم به‌جای می، اواسط ژانویه شروع می‌شه.</p>
<p><strong>عمومی:</strong> تو FC Lite تیم‌های ناخواسته موقع رندوم Kick-Off دیگه نمی‌آن.</p>

{_story_frame(
    src='/blog-media/fc27-grounds-bucketball.webp',
    alt='The Grounds و Bucketball در FC 27',
    caption='The Grounds؛ بخشی از باگ‌گیری همین آپدیت و یادداشت ۲ اکتبر EA.',
)}

{_story_frame(
    src='/blog-media/fc27-gameplay-notes.webp',
    alt='تصویر Pitch Notes گیم‌پلی FC 27',
    caption='تصویر Pitch Notes گیم‌پلی EA؛ این آپدیت بالانس را عوض نکرده.',
)}

<h2>The Grounds هنوز مشکل داره</h2>
<p>EA ۲ اکتبر نوشت Kickabout محبوبیت زیاد داره ولی پیدا کردن بازیکن برای بقیهٔ فعالیت‌ها سخته. استقامت بی‌نهایت Clubs هم با v1.0.1 جاش رو به خستگی بلندمدت داد.</p>
<p>تو همان یادداشت، تو لیست «در حال بررسی»: هزینهٔ اشتباه Archetype Point بعضی ارتقاها و رفتار عجیب دروازه‌بان‌ها تو ۱ به ۱. چند مورد دیگه هم تو تست‌اند، از جمله باز شدن نقشه وقتی تو صفی. تاریخ رفع هیچ‌کدوم نیومده.</p>

<h2>فصل دوم کی می‌آد؟</h2>
<p>EA گفته فصل اول، <strong>Ones to Watch</strong>، تا ۲۲ اکتبر ادامه داره. <strong>فصل دوم ۲۲ اکتبر شروع می‌شه و تا ۳ دسامبر می‌ره</strong>. بعدش فصل سوم تا ۱۴ ژانویه ۲۰۲۷ و فصل چهارم تا ۲۵ فوریه.</p>
<p>MP1st نوشته آپدیت بعدی هم احتمالاً همین ماه می‌آد. EA تاریخ رسمی نداده.</p>

<blockquote class="blog-story-pull">
<p>فصل اول تا ۲۲ اکتبر ۲۰۲۶ است و فصل دوم از همان روز تا ۳ دسامبر ادامه داره.</p>
</blockquote>

<h2>برای خرید چی؟</h2>
<p>آپدیت ادیشن رو عوض نمی‌کنه. اگه اکانت قانونی FC 27 می‌خوای، ادیشن و ظرفیت رو از جدول همان روز ببین.</p>
<ul>
<li><a href="/guides/fc-27">راهنمای فیفا ۲۷</a></li>
<li><a href="/blog/{FC27_REVIEWS_SLUG}">امتیاز متاکریتیک و نقد کاربرها</a></li>
<li><a href="/blog/{FC27_LITE_SLUG}">فیفا ۲۷ Lite رایگان روز لانچ</a></li>
<li><a href="/blog/gheymat-account-fc-27">راهنمای خرید FC 27</a></li>
<li><a href="/game/ps-ea-fc-27">جدول مقایسه قیمت اکانت قانونی FC 27</a></li>
</ul>
{_cta('ps-ea-fc-27', 'مقایسه قیمت اکانت FC 27')}
</section>

{_faq_html([
    (
        'آپدیت v1.0.4 بالانس بازی رو عوض کرده؟',
        'خیر؛ EA صریح نوشته این آپدیت هیچ تغییر بالانس و تنظیم گیم‌پلی نداره.',
    ),
    (
        'خطای Service Unavailable بعد از بازی FUT رفع شده؟',
        'آره؛ EA این خطا رو تو v1.0.4 درست کرده.',
    ),
    (
        'فصل دوم ۲۲ اکتبر شروع می‌شه؟',
        'آره؛ فصل اول تا ۲۲ اکتبر ۲۰۲۶ است و فصل دوم از همان روز تا ۳ دسامبر ادامه داره.',
    ),
    (
        'باگ‌های The Grounds تموم شدن؟',
        'خیر؛ EA تو یادداشت ۲ اکتبر نوشته هزینهٔ Archetype Point و رفتار دروازه‌بان تو ۱ به ۱ در حال بررسی است و یادداشت v1.0.4 هم چیزی دربارهٔ‌شون ننوشته.',
    ),
    (
        'قیمت اکانت قانونی FC 27 چقدره؟',
        'ادیشن و ظرفیت رو مشخص کن، بعد همان روز از جدول مقایسه قیمت ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': AION2_LAUNCH_SLUG,
        'title': 'Aion 2 launched free on Steam and passed 400,000 players',
        'title_fa': 'Aion 2 رایگان اومد؛ روز اول بالای ۴۰۰ هزار نفر',
        'excerpt_fa': (
            'Aion 2 از ۵ اکتبر روی استیم رایگان شد و NC گفته روز اول بالای ۴۰۰ هزار نفر همزمان بودن. '
            'فقط PC است؛ بعضی آیکون‌ها و کارت‌ها با هوش مصنوعی ساخته شدن.'
        ),
        'cover_image': '/blog-media/aion2-boss.webp',
        'game_ids': [],
        'body_fa': """
<section class="blog-story" aria-label="لانچ رایگان Aion 2">
<p class="blog-story-kicker">خبر · Aion 2 · استیم · مهر ۱۴۰۵</p>
<p class="blog-lead"><strong>Aion 2</strong> از ۵ اکتبر روی استیم رایگان شد و روز اول شلوغ شد. <a href="https://www.gamespress.com/AION-2-ASCENDS-TO-NEW-HEIGHTS-400000-PLUS-CONCURRENT-PLAYERS-AND-1-ACR" rel="noopener noreferrer" target="_blank">NC</a> گفته همون روز بالای ۴۰۰ هزار نفر همزمان آنلاین بودن.</p>

<p class="blog-story-punch"><strong>دانلود رایگانه، خرید داخل بازی داره، و کنسول نیست. جدول اکانت پلی‌استیشن برای Aion 2 نداریم.</strong></p>

<figure class="blog-story-frame"><img src="/blog-media/aion2-boss.webp" alt="نبرد با باس بال‌دار سرخ در آتش، از اسکرین‌شات رسمی Aion 2" width="960" height="540" loading="lazy" /><figcaption>نبرد با باس بال‌دار. اسکرین‌شات رسمی صفحهٔ استیم.</figcaption></figure>

<h2>روز اول چقدر شلوغ بود؟</h2>
<p>ارلی‌اکسس از ۳۰ سپتامبر (۸ مهر) باز بود. NC گفته پیک همزمان همان دوره از ۱۷۰ هزار نفر رد شد. لانچ رایگان ۵ اکتبر (۱۳ مهر) جمعیت را برد بالا.</p>
<p><a href="https://www.thegamer.com/aion-2-huge-steam-launch/" rel="noopener noreferrer" target="_blank">TheGamer</a> پیک چارت استیم را ۳۹۷٬۹۰۵ نوشته. این نزدیک حرف NC است، نه یک رکورد دوم. <a href="https://www.invenglobal.com/articles/26899/aion-2-enters-top-5-most-played-games-on-steam-following-official-launch" rel="noopener noreferrer" target="_blank">Inven</a> روز ۷ اکتبر نوشته Aion 2 سومین بازی از نظر بازیکن همزمان و پنجمین از نظر بازیکن روزانهٔ استیم بوده.</p>

<figure class="blog-story-frame"><img src="/blog-media/aion2-flight.webp" alt="پرواز با موجود بال‌دار صورتی بالای اقیانوس و شهر ساحلی Aion 2" width="960" height="540" loading="lazy" /><figcaption>پرواز بالای دریا. اسکرین‌شات رسمی استیم؛ آسمان این‌جا مسیر جنگ است، نه فقط نقشه.</figcaption></figure>

<h2>بازی چیه؟</h2>
<p><a href="https://store.steampowered.com/app/3393110/AION_2/" rel="noopener noreferrer" target="_blank">صفحهٔ استیم</a> Aion 2 را یک MMORPG روی Unreal Engine 5 معرفی کرده. دنیا را ۳۶ برابر Aion اول نوشته. پرواز وسیلهٔ رد شدن از شهر نیست؛ خودِ جنگ است. زیر آب هم می‌شه رفت.</p>
<p>بیش از ۲۰۰ دانجن آمده: تک‌نفره، گروه ۵ نفره و گروه ۱۰ نفره. فصل، جدول رتبه و رویداد دنیای باز هم جزو همین توضیح رسمی است. روی ویندوز است و خرید داخل بازی دارد.</p>

<figure class="blog-story-frame"><img src="/blog-media/aion2-combat.webp" alt="مبارزهٔ جادویی در غروب با موجودهای زرهی، گیم‌پلی Aion 2" width="960" height="540" loading="lazy" /><figcaption>یه درگیری زمینی وسط غروب. اسکرین‌شات رسمی استیم.</figcaption></figure>

<figure class="blog-story-frame"><img src="/blog-media/aion2-dive.webp" alt="شنا در غار زیر آب با گیاهان نورانی در Aion 2" width="960" height="540" loading="lazy" /><figcaption>غواصی داخل غار. اسکرین‌شات رسمی استیم.</figcaption></figure>

<h2>هوش مصنوعی کجای کاره؟</h2>
<p>استیم از زبان سازنده نوشته بعضی از فایل‌های داخل بازی با کمک ابزار هوش مصنوعی ساخته شدن. طراحی کارت‌های Arcana و بعضی آیکون‌ها از همین جنس‌اند.</p>
<p>تا اینجا همین. صفحه نگفته گیم‌پلی، نقشه یا داستان را هوش مصنوعی ساخته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: لانچ رایگان ۵ اکتبر روی PC، حرف NC دربارهٔ بالای ۴۰۰ هزار نفر، و افشای استیم دربارهٔ آیکون و کارت Arcana. چی شایعه است: اینکه کل بازی با هوش مصنوعی ساخته شده، یا PlayStation همین هفته می‌آد.</strong></p>

<h2>ریویو استیم</h2>
<p>تا ۷ اکتبر استیم ۷٬۶۳۵ ریویو دارد و ۶۲ درصدشان مثبت است. برچسب صفحه Mixed است. فردا این عدد عوض می‌شه.</p>

<h2>برای گیمر ایرانی یعنی چی؟</h2>
<p>اگه PC داری از استیم رایگان نصب می‌شه. پول داخل بازی به دلار است. نسخهٔ PlayStation اعلام نشده، پس قیمت اکانت کنسول برای این بازی روی کورمگا نیست.</p>
<p><a href="https://store.steampowered.com/app/3393110/AION_2/" rel="noopener noreferrer" target="_blank">صفحهٔ استیم Aion 2</a></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>Aion 2 رایگانه؟</summary><div class="blog-faq-a"><p>آره؛ دانلود از استیم رایگان است. خرید داخل بازی دارد.</p></div></details>
<details class="blog-faq-item"><summary>روی PlayStation هست؟</summary><div class="blog-faq-a"><p>خیر؛ صفحهٔ استیم فقط ویندوز را نوشته.</p></div></details>
<details class="blog-faq-item"><summary>روز اول واقعاً ۴۰۰ هزار نفر بود؟</summary><div class="blog-faq-a"><p>آره؛ NC روز ۶ اکتبر گفته بالای ۴۰۰ هزار همزمان. TheGamer پیک چارت را ۳۹۷٬۹۰۵ نوشته.</p></div></details>
<details class="blog-faq-item"><summary>کل بازی با هوش مصنوعی ساخته شده؟</summary><div class="blog-faq-a"><p>خیر؛ استیم نوشته بعضی فایل‌ها، کارت‌های Arcana و بعضی آیکون‌ها با ابزار هوش مصنوعی ساخته شدن.</p></div></details>
<details class="blog-faq-item"><summary>کی لانچ شد؟</summary><div class="blog-faq-a"><p>۵ اکتبر ۲۰۲۶، ۱۳ مهر. ارلی‌اکسس از ۳۰ سپتامبر (۸ مهر) باز بود.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': GTA6_LAUNCH_TRAILER_SLUG,
        'title': 'GTA 6 launch trailer is out, with a new song',
        'title_fa': 'تریلر لانچ GTA 6 اومد؛ مو بلند Jason و پابند Lucia',
        'excerpt_fa': (
            'راکستار ۱۵ اکتبر تریلر لانچ GTA 6 را داد. آهنگ Flower in a Hurricane '
            'روی آلبوم رسمی می‌آید و بازی همان ۱۹ نوامبر است.'
        ),
        'cover_image': '/blog-media/gta6-launch-keyart.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<section class="blog-story" aria-label="تریلر لانچ GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۳ مهر ۱۴۰۵</p>
<p class="blog-lead">راکستار ۱۵ اکتبر (۲۳ مهر) تریلر لانچ <strong>GTA 6</strong> را داد. <a href="https://www.gamesradar.com/games/grand-theft-auto/gta-6-launch-trailer/" rel="noopener noreferrer" target="_blank">GamesRadar</a> نوشته آهنگ تازه‌اش Flower in a Hurricane است و قرار است روی آلبوم رسمی باشد.</p>

<p class="blog-story-punch"><strong>بازی همان ۱۹ نوامبر روی PS5 و Xbox Series X|S می‌آد. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. جزئیات انتشار اینجاست: <a href="/landing/gta6">راهنمای جی‌تی‌ای ۶</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/gta6-launch-keyart.webp" alt="پوستر رسمی تریلر لانچ GTA 6؛ Lucia با پابند روی ماشین قرمز نشسته و Jason کنارش ایستاده" width="960" height="540" loading="lazy" /><figcaption>پوستر رسمی تریلر لانچ. Lucia پابند الکترونیکی دارد. پایین پوستر همان ۱۹ نوامبر ۲۰۲۶ نوشته شده.</figcaption></figure>

<h2>توی تریلر چی دیده می‌شه؟</h2>
<p>Jason بخش زیادی از تریلر مو بلند دارد. همان اول از خروج نه‌چندان شیک از ارتش حرف می‌زند. تی‌شرت ارتش تنش است.</p>

<figure class="blog-story-frame"><img src="/blog-media/gta6-launch-army.webp" alt="Jason با مو بلند و تی‌شرت ارتش کنار ماشین قرمز، Lucia کنارش، فریم تریلر لانچ GTA 6" width="960" height="540" loading="lazy" /><figcaption>مو بلند Jason و تی‌شرت ارتش، کنار Lucia. فریم تریلر لانچ.</figcaption></figure>

<p>Lucia پابند الکترونیکی دارد و یک‌جا می‌پرسد «حالمون خوب می‌شه؟» آهنگ Flower in a Hurricane کار Justice است، با Tame Impala، SZA و King Gizzard &amp; The Lizard Wizard. راکستار گفته این قطعه روی آلبوم رسمی می‌آید. <a href="/blog/خبر-gta-6-آلبوم-the-album">لیست آهنگ</a> قبلی همین آلبوم است؛ این قطعه تازه‌اش است.</p>
<p>تریلر روی PS5 ضبط شده. عرضه هنوز PS5 و Xbox Series X|S است. برای PC تاریخی نیامده. مصاحبهٔ <a href="/blog/خبر-gta-6-مصاحبه-love-جیسون-لوسیا">LOVE</a> جدا بود؛ این خود تریلر لانچ است.</p>
<p>ویدیو رسمی: <a href="https://www.rockstargames.com/newswire/article/517572321a549a/watch-the-grand-theft-auto-vi-launch-trailer" rel="noopener noreferrer" target="_blank">نیوزوایر راکستار</a> و <a href="https://www.youtube.com/watch?v=rz1B4B2yBZY" rel="noopener noreferrer" target="_blank">یوتیوب راکستار</a>.</p>

<p class="blog-story-punch"><strong>چی قطعیه: تریلر لانچ ۱۵ اکتبر، آهنگ Flower in a Hurricane روی آلبوم رسمی، ضبط روی PS5، و تاریخ ۱۹ نوامبر. چی شایعه است: عوض شدن تاریخ یا کنسول، و اینکه این ویدیو همان مصاحبهٔ LOVE است.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>تریلر لانچ GTA 6 اومده؟</summary><div class="blog-faq-a"><p>آره؛ راکستار ۱۵ اکتبر ۲۰۲۶، ۲۳ مهر، داده.</p></div></details>
<details class="blog-faq-item"><summary>تاریخ انتشار عوض شد؟</summary><div class="blog-faq-a"><p>خیر؛ همان ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است.</p></div></details>
<details class="blog-faq-item"><summary>تریلر روی PS5 ضبط شده؟</summary><div class="blog-faq-a"><p>آره؛ GamesRadar نوشته ضبط روی PS5 بوده.</p></div></details>
<details class="blog-faq-item"><summary>آهنگ تازهٔ تریلر چیه؟</summary><div class="blog-faq-a"><p>Flower in a Hurricane، کار Justice با Tame Impala، SZA و King Gizzard &amp; The Lizard Wizard. قرار است روی آلبوم رسمی باشد.</p></div></details>
<details class="blog-faq-item"><summary>این همان مصاحبهٔ LOVE است؟</summary><div class="blog-faq-a"><p>خیر؛ مصاحبه جدا بود. این تریلر لانچ است.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': GTA6_TV_AD_SLUG,
        'title': 'GTA 6 launch trailer is now a TV commercial',
        'title_fa': 'تبلیغ تلویزیونی GTA 6 آمد؛ همان تریلر با فریم اضافه',
        'excerpt_fa': (
            'از ۲۰ اکتبر تبلیغ تلویزیونی GTA 6 وسط NBA پخش شد. '
            'دو کات از تریلر لانچ است و تاریخ ۱۹ نوامبر سر جاست.'
        ),
        'cover_image': '/blog-media/gta6-tv-billboard.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<section class="blog-story" aria-label="تبلیغ تلویزیونی GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۸ مهر ۱۴۰۵</p>
<p class="blog-lead">از ۲۰ اکتبر (۲۸ مهر) تبلیغ تلویزیونی <strong>GTA 6</strong> وسط بازی‌های NBA پخش شد. <a href="https://www.polygon.com/grand-theft-auto-gta-6-launch-trailer-tv-commercial-changes/" rel="noopener noreferrer" target="_blank">Polygon</a> ۲۳ اکتبر نوشته این همان تریلر لانچ است، در دو کات.</p>

<p class="blog-story-punch"><strong>بازی همان ۱۹ نوامبر روی PS5 و Xbox Series X|S می‌آد. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. خود تریلر اینجاست: <a href="/blog/خبر-gta-6-تریلر-لانچ">تریلر لانچ ۱۵ اکتبر</a>. راهنمای خرید: <a href="/landing/gta6">راهنمای جی‌تی‌ای ۶</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/gta6-tv-billboard.webp" alt="بیلبورد بلند GTA 6 روی ساختمان، با تاریخ ۱۹ نوامبر ۲۰۲۶" width="960" height="540" loading="lazy" /><figcaption>تبلیغ از صفحهٔ یوتیوب آمده بیرون. روی این بیلبورد هم همان ۱۹ نوامبر ۲۰۲۶ نوشته شده.</figcaption></figure>

<h2>دو کات چه فرقی دارند؟</h2>
<p>کات حدود ۳۰ ثانیه صحنه‌های دوش را بریده. کات حدود ۹۰ ثانیه آن صحنه‌ها را نگه داشته و تصویر تبلیغ PS5 را از اول ویدیو برداشته. چند لحظه کمی بلندتر شده: نیم‌چرخش اضافه در رقص Raul، شروع دورترِ هواپیما، و خم شدن Lucia بعد از هل کوچک Jason.</p>
<p>لوگوی Xbox در نسخهٔ تلویزیون نیست. راکستار دلیلش را نگفته.</p>

<figure class="blog-story-frame"><img src="/blog-media/gta6-tv-iguana.webp" alt="ایگوانای سبز کنار خیابان در فریم تریلر لانچ GTA 6" width="960" height="540" loading="lazy" /><figcaption>فریم تریلر لانچ. تبلیغ تلویزیون از همین ویدیو بریده شده و گیم‌پلی تازه‌ای نشان نمی‌دهد.</figcaption></figure>

<p class="blog-story-punch"><strong>چی قطعیه: پخش از ۲۰ اکتبر، دو کات، چند فریم بلندتر، و نبودن لوگوی Xbox. چی شایعه است: عوض شدن تاریخ ۱۹ نوامبر، یا اینکه راکستار حذف لوگو را قرارداد PlayStation اعلام کرده.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>تبلیغ تلویزیونی همان تریلر لانچ است؟</summary><div class="blog-faq-a"><p>آره؛ دو کات از تریلر ۱۵ اکتبر است، نه یک ویدیوی تازه.</p></div></details>
<details class="blog-faq-item"><summary>تاریخ ۱۹ نوامبر عوض شد؟</summary><div class="blog-faq-a"><p>خیر؛ همان ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است.</p></div></details>
<details class="blog-faq-item"><summary>گیم‌پلی تازه نشان داده؟</summary><div class="blog-faq-a"><p>خیر؛ فرق‌ها چند فریم بلندتر و برش بعضی نماهاست.</p></div></details>
<details class="blog-faq-item"><summary>چرا لوگوی Xbox در تبلیغ نیست؟</summary><div class="blog-faq-a"><p>راکستار دلیل را نگفته. اینکه پای قرارداد PlayStation در میان است هنوز اعلام رسمی نشده.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': FC27_GROUNDS_RESET_SLUG,
        'title': 'FC 27 resets spent Grounds attribute points',
        'title_fa': 'امتیاز The Grounds فیفا ۲۷ ریست شد؛ سطح سر جاست',
        'excerpt_fa': (
            'EA ۱۹ اکتبر گفت هزینهٔ بعضی امتیازهای The Grounds غلط بوده. '
            'امتیاز خرج‌شده تا ظهر ۳۰ مهر ریست می‌شود و سطح می‌ماند.'
        ),
        'cover_image': '/blog-media/fc27-grounds-archetypes.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': """
<section class="blog-story" aria-label="ریست امتیاز The Grounds">
<p class="blog-story-kicker">خبر · FC 27 · ۲۷ مهر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.ea.com/games/ea-sports-fc/fc-27/news/fc-27-the-grounds-developer-archetypes-update" rel="noopener noreferrer" target="_blank">EA</a> ۱۹ اکتبر (۲۷ مهر) گفته هزینهٔ بعضی امتیازهای The Grounds غلط بوده. ریست تا ۲۲ اکتبر، ساعت ۲ صبح پاسیفیک است؛ یعنی ۳۰ مهر، حدود ۱۲:۳۰ ظهر به وقت تهران.</p>

<p class="blog-story-punch"><strong>سطح و کل امتیاز هر آرکیتایپ می‌ماند. اگه اکانت قانونی می‌خوای، ادیشن و ظرفیت را مشخص کن و قیمت همان روز را از جدول ببین.</strong></p>
<p>شروع قیمت: <a href="/game/ps-ea-fc-27">جدول اکانت قانونی FC 27</a>. راهنما: <a href="/guides/fc-27">راهنمای فیفا ۲۷</a>. آپدیت قبلی، بدون تغییر بالانس، اینجاست: <a href="/blog/خبر-fc-27-آپدیت-v1-0-4-فصل-دوم">نسخهٔ v1.0.4</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/fc27-grounds-archetypes.webp" alt="کاور رسمی به‌روزرسانی آرکیتایپ‌های The Grounds در FC 27" width="960" height="540" loading="lazy" /><figcaption>کاور رسمی همین یادداشت EA برای ریست آرکیتایپ‌های The Grounds.</figcaption></figure>

<h2>چه چیزی عوض می‌شود؟</h2>
<p>هزینهٔ بعضی ویژگی‌ها با هویت آرکیتایپ جور می‌شود. گزینهٔ Attacking Positioning دیگر شرط تخصص نیست، تا امتیاز را آزادتر پخش کنی. امتیازی که قبلاً خرج کرده‌ای پاک می‌شود و باید دوباره بچینی‌اش.</p>
<p>اگه قبلاً یک Pro ساخته باشی، ۵٬۰۰۰ Club Coin و یک ضریب ۱٫۷۵ برای ۶ بازی می‌گیری. سطح خود Pro پاک نمی‌شود.</p>
<p>این خبر قیمت اکانت را عوض نمی‌کند. قیمت فروشگاه را همان روز از جدول ببین.</p>

<p class="blog-story-punch"><strong>چی قطعیه: اعلام ۱۹ اکتبر EA، ریست امتیاز خرج‌شده تا ظهر ۳۰ مهر، ماندن سطح، و جایزهٔ سکه برای کسی که Pro دارد. چی شایعه است: اینکه کل پیشرفت یا سطح Pro پاک شده.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>امتیازهای خرج‌شده پاک می‌شود؟</summary><div class="blog-faq-a"><p>آره؛ باید دوباره پخش‌شان کنی. سطح و کل امتیاز هر آرکیتایپ می‌ماند.</p></div></details>
<details class="blog-faq-item"><summary>باید Pro را از اول بسازم؟</summary><div class="blog-faq-a"><p>خیر؛ همان Pro می‌ماند و فقط چینش امتیاز عوض می‌شود.</p></div></details>
<details class="blog-faq-item"><summary>سکه می‌دهند؟</summary><div class="blog-faq-a"><p>آره؛ اگر قبلاً Pro ساخته باشی، ۵٬۰۰۰ Club Coin و ضریب ۱٫۷۵ برای ۶ بازی.</p></div></details>
<details class="blog-faq-item"><summary>قیمت اکانت FC 27 عوض شد؟</summary><div class="blog-faq-a"><p>خیر؛ این ریست داخل The Grounds است. قیمت را همان روز از جدول ببین.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': MW4_LAUNCH_SLUG,
        'title': 'Modern Warfare 4 is out with campaign and DMZ',
        'title_fa': 'Modern Warfare 4 آمد؛ کمپین و DMZ از ۲۳ اکتبر',
        'excerpt_fa': (
            'Activision ۲۳ اکتبر Modern Warfare 4 را منتشر کرد. '
            'روی PS5 و Xbox Series و PC و Switch 2 است و روز اول Game Pass نیست.'
        ),
        'cover_image': '/blog-media/mw4-launch-tout.webp',
        'game_ids': ['ps-call-of-duty-modern-warfare-4-2026'],
        'body_fa': """
<section class="blog-story" aria-label="لانچ Modern Warfare 4">
<p class="blog-story-kicker">خبر · Modern Warfare 4 · ۱ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.callofduty.com/blog/2026/10/call-of-duty-modern-warfare-4-live-worldwide-now" rel="noopener noreferrer" target="_blank">Activision</a> ۲۳ اکتبر (۱ آبان) گفته <strong>Modern Warfare 4</strong> منتشر شده. کمپین، ۲۰ نقشهٔ مولتی‌پلیر و حالت DMZ در Hajin همان روز باز است.</p>

<p class="blog-story-punch"><strong>روی PS4 و Xbox One نیست و تا تعطیلات ۲۰۲۷ روی Game Pass نمی‌آید. ادیشن را در عنوان آفر ببین، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-call-of-duty-modern-warfare-4-2026">جدول قیمت Modern Warfare 4</a> شروع کن. ظرفیت را هم داخل همان آفر چک کن.</p>

<figure class="blog-story-frame"><img src="/blog-media/mw4-launch-tout.webp" alt="کاور رسمی لانچ Modern Warfare 4 با سه سرباز و نوشتهٔ Available Now" width="960" height="540" loading="lazy" /><figcaption>کاور رسمی روز لانچ. Activision، ۲۳ اکتبر ۲۰۲۶.</figcaption></figure>

<h2>کجا می‌شود بازی کرد؟</h2>
<p>پلتفرم‌ها PS5، Xbox Series X|S، PC و Switch 2 است. PS4 و Xbox One در این لانچ نیستند. بازی جدا از Black Ops 7 فروخته می‌شود.</p>

<figure class="blog-story-frame"><img src="/blog-media/mw4-dmz.webp" alt="دو سرباز زیر هلیکوپتر در حالت DMZ بازی Modern Warfare 4" width="960" height="540" loading="lazy" /><figcaption>حالت استخراج DMZ در Hajin. همان روز لانچ باز است.</figcaption></figure>

<figure class="blog-story-frame"><img src="/blog-media/mw4-campaign.webp" alt="سرباز با کلاه ایمنی و سلاح کنار خودروی زرهی در Modern Warfare 4" width="960" height="540" loading="lazy" /><figcaption>فریم رسمی کمپین. تصویر روز انتشار Activision.</figcaption></figure>

<p>در <a href="https://www.callofduty.com/blog/2026/10/call-of-duty-intel-modern-warfare-4-launch-xbox-game-pass" rel="noopener noreferrer" target="_blank">یادداشت ۱۵ اکتبر</a> آمده که این بازی تا تعطیلات ۲۰۲۷ داخل Game Pass نمی‌آید و باید جدا خریده شود.</p>

<p class="blog-story-punch"><strong>چی قطعیه: انتشار ۲۳ اکتبر، چهار پلتفرم، DMZ در Hajin، و نبودن روی Game Pass تا تعطیلات ۲۰۲۷. چی شایعه است: اینکه اکانت Black Ops 7 این بازی را هم باز می‌کند، یا روز اول روی PS4 می‌آید.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>Modern Warfare 4 آمده؟</summary><div class="blog-faq-a"><p>آره؛ Activision ۲۳ اکتبر ۲۰۲۶، ۱ آبان، گفته بازی منتشر شده.</p></div></details>
<details class="blog-faq-item"><summary>روی PS4 هست؟</summary><div class="blog-faq-a"><p>خیر؛ لانچ روی PS5، Xbox Series X|S، PC و Switch 2 است.</p></div></details>
<details class="blog-faq-item"><summary>روز اول روی Game Pass است؟</summary><div class="blog-faq-a"><p>خیر؛ Activision ۱۵ اکتبر گفته تا تعطیلات ۲۰۲۷ روی Game Pass نمی‌آید.</p></div></details>
<details class="blog-faq-item"><summary>DMZ همان روز باز است؟</summary><div class="blog-faq-a"><p>آره؛ حالت استخراج در Hajin با کمپین و ۲۰ نقشهٔ مولتی‌پلیر همان روز باز است.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': GTA6_EDGE_PREVIEW_SLUG,
        'title': 'GTA 6 Edge preview reveals fuel, transit and smarter police',
        'title_fa': 'جزئیات تازه GTA 6؛ بنزین، قطار و پلیس دقیق‌تر',
        'excerpt_fa': (
            'نمایش ۹۰ دقیقه‌ای GTA 6 برای Edge از بنزین خودرو، حمل‌ونقل عمومی، '
            'ردیابی پلیس و رابطهٔ چهارمرحله‌ای Jason و Lucia پرده برداشت.'
        ),
        'cover_image': '/blog-media/gta6-edge-robbery.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<section class="blog-story" aria-label="جزئیات نمایش GTA 6 برای مجله Edge">
<p class="blog-story-kicker">خبر · GTA 6 · ۷ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.gtaboom.com/gta-6-edge-preview-new-gameplay-details-5848" rel="noopener noreferrer" target="_blank">GTA BOOM</a> ۲۹ اکتبر از نمایش حدود ۹۰ دقیقه‌ای نسخهٔ درحال‌ساخت <strong>GTA 6</strong> برای Edge نوشته؛ Rob Nelson بازی کرده و دربارهٔ خودرو، پلیس، شهر و رابطهٔ Jason و Lucia توضیح داده.</p>

<p class="blog-story-punch"><strong>عرضه هنوز ۱۹ نوامبر روی PS5 و Xbox Series X|S است. اگه اکانت قانونی می‌خوای، ادیشن و ظرفیت را مشخص کن و قیمت همان روز را از جدول ببین.</strong></p>
<p>قیمت‌ها: <a href="/game/ps-gta6">جدول اکانت قانونی GTA 6</a>. مسیر خرید و تاریخ‌ها: <a href="/landing/gta6">راهنمای GTA 6</a>.</p>

<figure class="blog-video">
<div class="blog-video-frame">
<iframe src="https://www.youtube-nocookie.com/embed/rz1B4B2yBZY" title="تریلر لانچ GTA 6" data-poster="/blog-media/gta6-launch-trailer-poster.webp" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>
</div>
<figcaption>تریلر لانچ ۱۵ اکتبر، ویدیوی بعد از نگاه نتفلیکس. <a href="https://www.rockstargames.com/VI/launch-trailer" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی راکستار</a></figcaption>
</figure>

<figure class="blog-story-frame"><img src="/blog-media/gta6-edge-robbery.webp" alt="Jason کنار خودروی فرار و Lucia بیرون فروشگاه در تصویر تازه GTA 6" width="960" height="540" loading="lazy" /><figcaption>یکی از تصاویر تازهٔ ارائه‌شده همراه گزارش Edge؛ سرقت می‌تواند قبل از رسیدن پلیس هم به‌هم بریزد.</figcaption></figure>

<h2>ماشین فقط وسیلهٔ رفت‌وآمد نیست</h2>
<p>هر خودرو درجهٔ بنزین و سلامت موتور دارد. بنزین دیر تمام می‌شود و سوخت‌گیری سریع است، اما ماشینی که وسط فرار می‌دزدی شاید باک خالی یا ردیاب فعال داشته باشد. اپ Scooter Bros ماشین خودت را با راننده می‌فرستد و راننده با اسکوتر برمی‌گردد. اسلحه‌های بلند هم در صندوق ماشین نگه‌داری می‌شوند.</p>
<p>اپ WAINK ماشین‌های موردنیاز مال‌خرها را نشان می‌دهد. سالم رساندن ماشین پول بیشتری می‌دهد و خودروهای گران‌تر ممکن است موقعیت خودشان را برای پلیس بفرستند.</p>

<h2>پلیس چه چیزی ازت یادش می‌ماند؟</h2>
<p>سیستم Heat فقط یک نوار تعقیب نیست. پلیس می‌تواند ظاهر، لباس، سلاح، خودرو، همراه و تصویر دوربین مداربسته را ثبت کند. عوض کردن لباس، کنار گذاشتن سلاح قابل‌شناسایی یا جدا شدن از همراه بخشی از این سرنخ‌ها را پاک می‌کند.</p>
<p>در نمایش Edge، پلیس جلوی موتور نوار میخ انداخت و بعد واحد K9 به Jason رسید. هنگام فرار دونفره هم می‌شود کنترل را بین راننده و تیرانداز جابه‌جا کرد.</p>

<figure class="blog-story-frame"><img src="/blog-media/gta6-edge-bike.webp" alt="Lucia با اسلحه پشت سر Jason روی موتور در GTA 6" width="960" height="540" loading="lazy" /><figcaption>Jason می‌راند و Lucia آمادهٔ شلیک است؛ وسط فرار می‌شود نقش قابل‌کنترل را عوض کرد.</figcaption></figure>

<h2>قطار، رابطه و دنیای واکنش‌پذیر</h2>
<p>اتوبوس و قطار واقعاً مسیر دارند و می‌شود سوارشان شد. چرخهٔ شب‌و‌روز از GTA V طولانی‌تر است و طوفان می‌تواند فقط در بخشی از نقشه شکل بگیرد. باران روی جاده و حرکت قایق و هواپیما اثر می‌گذارد.</p>
<p>رابطهٔ Jason و Lucia چهار سطح نزدیکی دارد و با قدم‌زدن، ورزش، دوچرخه‌سواری یا رانندگی دونفره تغییر می‌کند. Nelson ازدواج را تأیید یا رد نکرده. پروفایل مجرمانه هم بین Professional و Irredeemable حرکت می‌کند و نحوهٔ رفتار با آدم‌ها روی داستان اثر می‌گذارد.</p>

<p class="blog-story-punch"><strong>چی قطعیه: نمایش Edge، بنزین و سلامت موتور، صندوق برای اسلحه، حمل‌ونقل عمومی، سرنخ‌های پلیس و رابطهٔ چهارمرحله‌ای. چی شایعه است: امکان ازدواج Jason و Lucia؛ راکستار جواب نداده.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>ماشین‌ها در GTA 6 بنزین تمام می‌کنند؟</summary><div class="blog-faq-a"><p>آره؛ درجهٔ بنزین دارند، ولی طبق نمایش Edge دیر خالی می‌شوند و سوخت‌گیری سریع است.</p></div></details>
<details class="blog-faq-item"><summary>قطار و اتوبوس قابل‌استفاده‌اند؟</summary><div class="blog-faq-a"><p>آره؛ مسیر دارند و می‌شود با آن‌ها در Leonida جابه‌جا شد.</p></div></details>
<details class="blog-faq-item"><summary>پلیس لباس و ماشین را به خاطر می‌سپارد؟</summary><div class="blog-faq-a"><p>آره؛ ظاهر، لباس، سلاح، خودرو، همراه و دوربین مداربسته می‌توانند بخشی از گزارش پلیس باشند.</p></div></details>
<details class="blog-faq-item"><summary>Jason و Lucia می‌توانند ازدواج کنند؟</summary><div class="blog-faq-a"><p>خیر؛ چنین قابلیتی تأیید نشده و Rob Nelson هم جواب قطعی نداده.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': FC27_BALANCE_UPDATE_SLUG,
        'title': 'FC 27 v1.2 will tune fullbacks, offside runs and kickoffs',
        'title_fa': 'آپدیت FC 27 آفساید و دفاع شروع بازی را اصلاح می‌کند',
        'excerpt_fa': (
            'EA گفته آپدیت v1.2 در میانهٔ نوامبر اولین بالانس گیم‌پلی FC 27 را '
            'با اصلاح فول‌بک، فرار آفساید، هوش حمله و دفاع شروع بازی می‌آورد.'
        ),
        'cover_image': '/blog-media/fc27-balance-runs.webp',
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': """
<section class="blog-story" aria-label="بالانس گیم‌پلی FC 27 در آپدیت v1.2">
<p class="blog-story-kicker">خبر · FC 27 · ۶ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.ea.com/games/ea-sports-fc/fc-27/news/fc27-october-gameplay-developer-notes" rel="noopener noreferrer" target="_blank">EA</a> در یادداشت ۲۸ اکتبر گفته اولین بالانس گیم‌پلی <strong>FC 27</strong> با آپدیت v1.2 در میانهٔ نوامبر می‌آید؛ تمرکز روی فول‌بک‌ها، آفساید، هوش حمله و دفاع بعد از شروع بازی است.</p>

<p class="blog-story-punch"><strong>این آپدیت ادیشن یا ظرفیت اکانت را عوض نمی‌کند. اگه قصد خرید داری، نوع اکانت را مشخص کن و قیمت همان روز فروشگاه‌ها را مقایسه کن.</strong></p>
<p>قیمت امروز: <a href="/game/ps-ea-fc-27">جدول اکانت قانونی FC 27</a>. توضیح ادیشن‌ها: <a href="/guides/fc-27">راهنمای فیفا ۲۷</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/fc27-balance-runs.webp" alt="Pedri در حال حمله و مدافع در حال بستن مسیر در تصویر رسمی FC 27" width="960" height="540" loading="lazy" /><figcaption>تغییرهای v1.2 بیشتر روی جای‌گیری بدون توپ و تصمیم بازیکن‌های کنترل‌شده با AI متمرکزند.</figcaption></figure>

<h2>پنج تغییر اصلی v1.2</h2>
<p>فول‌بک‌ها خط دفاع را منظم‌تر نگه می‌دارند و فقط وقتی تهدید واقعی وجود دارد دنبال مهاجم می‌روند. مهاجم‌های AI هم خط دفاع را بهتر می‌خوانند تا کمتر بی‌دلیل در آفساید بمانند.</p>
<p>بازیکن‌های هجومی باید اطراف محوطه جریمه فرارهای حمایتی هدفمندتری داشته باشند. بعد از Kick-Off نیز خط دفاع بالاتر می‌ایستد تا دویدن مستقیم تا محوطه سخت‌تر شود.</p>
<p>تعویض خودکار بازیکن برای توپ‌های رهاشده هم اصلاح می‌شود؛ مشخصاً بعد از تکل موفق هم‌تیمی، پاس سر و شوتی که به بیرون می‌رود، بازی باید بازیکن نزدیک‌تر به توپ را انتخاب کند.</p>

<h2>چه چیزهایی هنوز درحال بررسی‌اند؟</h2>
<p>فشار زیاد خط دفاعی بالا، برخورد بازیکن‌های ریز و درشت، بعضی مدل‌های شوت و جای‌گیری دروازه‌بان هنوز در فهرست بررسی EA هستند. این‌ها برای v1.2 قطعی اعلام نشده‌اند.</p>
<p>آپدیت v1.1 که ۲۷ اکتبر منتشر شد بیشتر از ۱۵۰ رفع باگ و تغییر رابط داشت، اما بالانس اصلی گیم‌پلی را دست نزد. پس v1.2 را با پچ فعلی اشتباه نگیر.</p>

<p class="blog-story-punch"><strong>چی قطعیه: عرضهٔ v1.2 در میانهٔ نوامبر و پنج اصلاح فول‌بک، آفساید، هوش حمله، Kick-Off و تعویض بازیکن. چی شایعه است: تغییر قطعی شوت، دروازه‌بان و خط دفاعی بالا در همین نسخه.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>آپدیت v1.2 FC 27 منتشر شده؟</summary><div class="blog-faq-a"><p>خیر؛ EA فقط بازهٔ میانهٔ نوامبر را اعلام کرده و تاریخ دقیق نداده.</p></div></details>
<details class="blog-faq-item"><summary>فرارهای آفساید کمتر می‌شود؟</summary><div class="blog-faq-a"><p>آره؛ EA گفته مهاجم‌های AI خط دفاع را بهتر می‌خوانند و فرار مؤثرتری می‌زنند.</p></div></details>
<details class="blog-faq-item"><summary>گل‌های شروع بازی اصلاح می‌شوند؟</summary><div class="blog-faq-a"><p>آره؛ خط دفاع بعد از Kick-Off بالاتر می‌ماند تا رسیدن مستقیم به محوطه سخت‌تر شود.</p></div></details>
<details class="blog-faq-item"><summary>آپدیت v1.1 بالانس گیم‌پلی داشت؟</summary><div class="blog-faq-a"><p>خیر؛ v1.1 بیشتر رفع باگ بود و اولین بالانس اصلی برای v1.2 برنامه‌ریزی شده.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': MW4_POSSESSION_UPDATE_SLUG,
        'title': 'Modern Warfare 4 October 29 update adds Possession',
        'title_fa': 'آپدیت Modern Warfare 4 مود Possession را اضافه کرد',
        'excerpt_fa': (
            'آپدیت ۲۹ اکتبر MW4 مود هالووینی Possession، XP بیشتر در مولتی‌پلیر '
            'و اصلاح درآمد مأموریت‌ها و باگ‌های DMZ را اضافه کرده است.'
        ),
        'cover_image': '/blog-media/mw4-possession-patch.webp',
        'game_ids': ['ps-call-of-duty-modern-warfare-4-2026'],
        'body_fa': """
<section class="blog-story" aria-label="آپدیت ۲۹ اکتبر Modern Warfare 4">
<p class="blog-story-kicker">خبر · Modern Warfare 4 · ۷ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://twistedvoxel.com/call-of-duty-modern-warfare-4-update-adds-possession-mode-and-multiplayer-fixes/" rel="noopener noreferrer" target="_blank">Twisted Voxel</a> در فهرست تغییرات ۳۰ اکتبر نوشته آپدیت روز قبل <strong>Modern Warfare 4</strong> مود هالووینی Possession را به پلی‌لیست آورده و سراغ XP، پایداری و باگ‌های Multiplayer و DMZ رفته.</p>

<p class="blog-story-punch"><strong>این پچ محتوای پایه یا ادیشن بازی را عوض نمی‌کند. اگه اکانت قانونی می‌خوای، ظرفیت و پلتفرم را در عنوان آفر ببین و قیمت همان روز را مقایسه کن.</strong></p>
<p>قیمت‌ها: <a href="/game/ps-call-of-duty-modern-warfare-4-2026">جدول اکانت قانونی Modern Warfare 4</a>. معرفی نسخهٔ اصلی: <a href="/blog/خبر-modern-warfare-4-لانچ">خبر لانچ MW4</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/mw4-possession-patch.webp" alt="دو سرباز Modern Warfare 4 کنار قطار در نقشه مولتی‌پلیر" width="960" height="540" loading="lazy" /><figcaption>آپدیت ۲۹ اکتبر بیشتر روی پلی‌لیست، پیشرفت و رفع باگ‌های Multiplayer و DMZ متمرکز است.</figcaption></figure>

<h2>Possession و XP بیشتر</h2>
<p>Possession یک Party Mode با حال‌وهوای هالووین است و از همین آپدیت داخل پلی‌لیست Multiplayer قرار گرفته. نرخ XP در چند حالت مولتی‌پلیر هم بالا رفته تا سرعت پیشرفت یکنواخت‌تر شود.</p>
<p>در بخش فنی، چند کرش و مشکل پایداری رفع شده. افکت مزاحم روی Lithium، نشانگر اشتباه نارنجک Concussion، خروج Recon Drone از نقشه Silkworm و چند مسیر خارج از محدوده در Mumbai هم داخل فهرست اصلاحات‌اند.</p>

<h2>DMZ چه تغییری کرده؟</h2>
<p>پاداش نقدی Dynamic Ops، Side Ops و تکرار Story Mission بیشتر شده. Scavenger دیگر نباید همان لحظهٔ ورود بازیکن را پیدا کند و مشکل برداشتن گروگان بعد از Assimilation هم اصلاح شده است.</p>
<p>برخورد هلیکوپتر دشمن با هلیکوپتر خروج، گیر کردن در بعضی نقاط Hajin، ظاهر نشدن بعضی Voice Logها و چند Exploit دیگر هم در فهرست رفع باگ آمده‌اند. جایزهٔ جلیقهٔ سه‌پلیت برای بازیکن‌هایی که قبلاً از سطح ۳۷ رد شده‌اند هنوز کامل توزیع نشده و Infinity Ward روی آن کار می‌کند.</p>

<p class="blog-story-punch"><strong>چی قطعیه: طبق فهرست تغییرات منتشرشده، Possession، XP بیشتر، پول بیشتر مأموریت‌های DMZ و چند رفع باگ آمده. چی شایعه است: اینکه این همان Season 1 یا یک بستهٔ داستانی تازه است.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>مود Possession به MW4 اضافه شده؟</summary><div class="blog-faq-a"><p>آره؛ در آپدیت ۲۹ اکتبر به پلی‌لیست Multiplayer اضافه شده.</p></div></details>
<details class="blog-faq-item"><summary>این آپدیت Season 1 است؟</summary><div class="blog-faq-a"><p>خیر؛ فهرست ۲۹ اکتبر یک آپدیت پچ و پلی‌لیست است، نه معرفی کامل Season 1.</p></div></details>
<details class="blog-faq-item"><summary>درآمد مأموریت‌های DMZ بیشتر شده؟</summary><div class="blog-faq-a"><p>آره؛ پاداش Dynamic Ops، Side Ops و تکرار Story Mission بالا رفته.</p></div></details>
<details class="blog-faq-item"><summary>مشکل جلیقهٔ سطح ۳۷ کاملاً حل شده؟</summary><div class="blog-faq-a"><p>خیر؛ برای بعضی بازیکن‌هایی که قبلاً از سطح ۳۷ رد شده‌اند هنوز درحال پیگیری است.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': MW4_ITAEWON_SLUG,
        'title': 'Activision will remove Itaewon footage from Modern Warfare 4',
        'title_fa': 'تصاویر فاجعه Itaewon از Modern Warfare 4 حذف می‌شود',
        'excerpt_fa': (
            'Activision بابت استفاده از سه ثانیه تصویر واقعی فاجعهٔ Itaewon در MW4 '
            'عذرخواهی کرده و حذف کامل آن را برای آپدیت ۱۲ نوامبر وعده داده است.'
        ),
        'cover_image': '/blog-media/mw4-itaewon-cinematic.webp',
        'game_ids': ['ps-call-of-duty-modern-warfare-4-2026'],
        'body_fa': """
<section class="blog-story" aria-label="حذف تصاویر فاجعه Itaewon از Modern Warfare 4">
<p class="blog-story-kicker">خبر · Modern Warfare 4 · ۸ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.digitaltoday.co.kr/en/view/122010/activision-to-remove-itaewon-tragedy-footage-from-call-of-duty-modern-warfare-4-apologises-to-bereaved-families" rel="noopener noreferrer" target="_blank">Digital Today</a> ۳۰ اکتبر گزارش داده Activision بابت استفاده از تصویر واقعی فاجعهٔ Itaewon در <strong>Modern Warfare 4</strong> عذرخواهی کرده و می‌خواهد آن را در آپدیت ۱۲ نوامبر حذف کند.</p>

<p class="blog-story-punch"><strong>این تغییر مربوط به یک سینماتیک کمپین است و ادیشن یا ظرفیت اکانت را عوض نمی‌کند. اگه قصد خرید داری، قیمت همان روز فروشگاه‌ها را در جدول مقایسه کن.</strong></p>
<p>صفحهٔ بازی: <a href="/game/ps-call-of-duty-modern-warfare-4-2026">قیمت اکانت قانونی Modern Warfare 4</a>. تغییرات گیم‌پلی اخیر: <a href="/blog/خبر-modern-warfare-4-آپدیت-possession">آپدیت Possession و DMZ</a>.</p>

<figure class="blog-story-frame"><img src="/blog-media/mw4-itaewon-cinematic.webp" alt="فریم تاریک سینماتیک خبری Modern Warfare 4 بدون نمایش صحنه واقعی حادثه" width="960" height="540" loading="lazy" /><figcaption>فریم سینماتیک مورد بحث. تصویر انتخاب‌شده صحنهٔ واقعی امدادرسانی را نشان نمی‌دهد.</figcaption></figure>

<h2>چه چیزی داخل بازی استفاده شده بود؟</h2>
<p>در شروع کمپین، بازی برای نشان دادن تلفات یک جنگ خیالی از تصاویر خبری واقعی استفاده می‌کند. حدود سه ثانیه از ویدیوی امدادرسانی فاجعهٔ ۲۹ اکتبر ۲۰۲۲ Itaewon هم بین این تصاویر قرار گرفته بود.</p>
<p>انجمن خانواده‌های قربانیان و کمیتهٔ مدنی ۲۸ اکتبر خواستار حذف صحنه شدند و استفاده از تصویر یک حادثهٔ واقعی برای سرگرمی را نامناسب دانستند. انجمن مصرف‌کنندگان بازی کره هم توضیح و عذرخواهی خواست.</p>

<h2>Activision چه گفته؟</h2>
<p>Activision در بیانیهٔ ۳۰ اکتبر برای خانواده‌ها و قربانیان عذرخواهی کرده و گفته تصویر در آپدیت ۱۲ نوامبر کامل حذف می‌شود.</p>
<p>متن توضیح شرکت این است: «Call of Duty: Modern Warfare 4 اثری داستانی است که با هدف ایجاد حس واقع‌گرایی ساخته شده؛ قصد ما از استفاده از تصاویر خبری واقعی، یادآوری حوادث تلخ از جمله فاجعهٔ Itaewon یا کم‌اهمیت جلوه دادن درد قربانیان نبود.»</p>
<p>تا قبل از آپدیت ۱۲ نوامبر، صحنه هنوز ممکن است در نسخهٔ فعلی کمپین دیده شود. گزارش فقط از حذف همان تصاویر حرف می‌زند، نه بازنویسی کل داستان یا حذف مرحله.</p>

<p class="blog-story-punch"><strong>چی قطعیه: استفادهٔ حدود سه‌ثانیه‌ای از تصویر واقعی، عذرخواهی ۳۰ اکتبر و وعدهٔ حذف در ۱۲ نوامبر. چی شایعه است: حذف کامل سینماتیک یا تغییر داستان کمپین.</strong></p>
</section>

<section class="blog-faq" aria-label="سوالات پرتکرار">
<h2>سوالات پرتکرار</h2>
<details class="blog-faq-item"><summary>Activision عذرخواهی کرده؟</summary><div class="blog-faq-a"><p>آره؛ ۳۰ اکتبر از خانواده‌ها و قربانیان عذرخواهی کرده.</p></div></details>
<details class="blog-faq-item"><summary>تصاویر همین حالا حذف شده‌اند؟</summary><div class="blog-faq-a"><p>خیر؛ حذف کامل برای آپدیت ۱۲ نوامبر اعلام شده.</p></div></details>
<details class="blog-faq-item"><summary>کل مرحله از بازی حذف می‌شود؟</summary><div class="blog-faq-a"><p>خیر؛ گزارش فقط حذف تصاویر واقعی از سینماتیک را تأیید می‌کند.</p></div></details>
<details class="blog-faq-item"><summary>این خبر روی بخش Multiplayer اثر دارد؟</summary><div class="blog-faq-a"><p>خیر؛ موضوع مربوط به سینماتیک کمپین است.</p></div></details>
</section>
""".strip(),
    },
    {
        'slug': GTA6_CODE_INBOX_SLUG,
        'title': 'GTA 6 physical box is code-in-box only',
        'title_fa': 'جعبه فیزیکی GTA 6 دیسک ندارد؛ فقط کد دانلود',
        'excerpt_fa': (
            'راکستار و فروشگاه‌ها گفته‌اند جعبه فیزیکی GTA 6 دیسک ندارد. '
            'از حدود ۱۲ نوامبر کد داخل جعبه را فعال کن تا پیش‌لود باز شود.'
        ),
        'cover_image': '/blog-media/gta6-code-inbox-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="جعبه فیزیکی GTA 6 فقط کد دانلود">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۹ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://gameinformer.com/2026/11/10/update-you-can-preload-grand-theft-auto-vi-on-ps5-and-xbox-today-and-you-should-because" rel="noopener noreferrer" target="_blank">Game Informer</a> ۱۰ نوامبر نوشته جعبهٔ فیزیکی <strong>GTA 6</strong> دیسک ندارد؛ داخلش کد دانلود است و از حدود ۱۲ نوامبر در خرده‌فروشی‌ها دیده می‌شود.</p>

<p class="blog-story-punch"><strong>بازی همان ۱۹ نوامبر روی PS5 و Xbox Series X|S می‌آید. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>شروع قیمت: <a href="/game/ps-gta6">جدول اکانت قانونی GTA 6</a>. مسیر خرید: <a href="/landing/gta6">راهنمای جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-code-inbox-cover.webp',
    alt='رندر جعبه Ultimate Edition بازی GTA 6 برای PS5 و Xbox',
    caption='رندر جعبهٔ Ultimate. داخل جعبه فیزیکی دیسک نیست؛ کد دانلود است.',
)}

<h2>جعبه یعنی چی؟</h2>
<p>نسخهٔ فیزیکی راکستار برای این بازی code-in-box است. کد را روی کنسول فعال می‌کنی و بازی را دیجیتال دانلود می‌کنی. برای پیش‌لود هم بعد از فعال‌سازی کد همان مسیر دیجیتال باز می‌شه.</p>
<p>تحویل جعبه از حدود ۱۲ نوامبر در فروشگاه‌های بیرون اعلام شده. روز عرضه هنوز ۱۹ نوامبر است؛ اگه جعبه را زودتر بگیری، فقط دانلود را زودتر شروع می‌کنی.</p>

{_story_frame(
    src='/blog-media/gta6-retail-case.webp',
    alt='جعبه فیزیکی PS5 از جلو و پشت با تاریخ ۱۹ نوامبر ۲۰۲۶',
    caption='نمونهٔ جعبهٔ PS5. پشت جعبه پیش‌خرید و ردهٔ سنی موقت را نشان می‌دهد، نه دیسک کامل.',
)}

<p>اعلان قدیمی‌تر قیمت و ادیشن اینجاست: <a href="/blog/{GTA6_PRELOAD_PRICE_SLUG}">پیش‌لود، قیمت دلار و کد داخل جعبه</a>. پیش‌لود زنده از ۱۰ نوامبر: <a href="/blog/{GTA6_PRELOAD_LIVE_SLUG}">پیش‌لود شروع شد</a>.</p>

<p class="blog-story-punch"><strong>چی قطعیه: جعبه بدون دیسک، کد دانلود، و تحویل خرده‌فروشی از حدود ۱۲ نوامبر. چی شایعه است: اینکه جعبه دیسک Blu-ray کامل بازی را دارد.</strong></p>
</section>

{_faq_html([
    (
        'جعبه فیزیکی GTA 6 دیسک دارد؟',
        'خیر؛ داخل جعبه کد دانلود است، نه دیسک کامل بازی.',
    ),
    (
        'با کد داخل جعبه می‌شود پیش‌لود کرد؟',
        'آره؛ بعد از فعال‌سازی کد، همان مسیر پیش‌لود دیجیتال باز می‌شود.',
    ),
    (
        'جعبه از کی در فروشگاه است؟',
        'از حدود ۱۲ نوامبر ۲۰۲۶ در خرده‌فروشی‌ها اعلام شده؛ روز عرضه هنوز ۱۹ نوامبر است.',
    ),
    (
        'این خبر قیمت اکانت ایران را عوض می‌کند؟',
        'خیر؛ ادیشن و ظرفیت را مشخص کن و قیمت همان روز را از جدول ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PRELOAD_LIVE_SLUG,
        'title': 'GTA 6 pre-load is live on PS5 and Xbox',
        'title_fa': 'پیش‌لود GTA 6 باز شد؛ حدود ۲۱۲ گیگ جا بگذار',
        'excerpt_fa': (
            'از ۱۰ نوامبر پیش‌لود GTA 6 روی PS5 و Xbox Series X|S باز است. '
            'حدود ۲۱۲ گیگ جا می‌خواهد و بازی ۱۹ نوامبر آنلاک می‌شود.'
        ),
        'cover_image': '/blog-media/gta6-preload-live-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="پیش‌لود GTA 6 شروع شد">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۹ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://blog.playstation.com/2026/11/10/pre-load-grand-theft-auto-vi-on-ps5-starting-today/" rel="noopener noreferrer" target="_blank">PlayStation Blog</a> و <a href="https://news.xbox.com/en-us/2026/11/10/grand-theft-auto-6-comes-to-xbox-cloud-gaming-november-19/" rel="noopener noreferrer" target="_blank">Xbox Wire</a> ۱۰ نوامبر (۱۹ آبان) نوشته‌اند پیش‌لود <strong>GTA 6</strong> برای پیش‌خرید دیجیتال روی PS5 و Xbox Series X|S باز است.</p>

<p class="blog-story-punch"><strong>حدود ۲۱۲ گیگ جا بگذار و همان ۱۹ نوامبر بازی کن. ادیشن و ظرفیت اکانت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">قیمت اکانت قانونی GTA 6</a>. راهنما: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-preload-live-cover.webp',
    alt='Jason و Lucia کنار ماشین قرمز در غروب؛ کاور خبر پیش‌لود GTA 6',
    caption='پیش‌لود زنده است. حدود ۲۱۲ گیگ جا بگذار؛ آنلاک همان ۱۹ نوامبر است.',
)}

<h2>کی و کجا؟</h2>
<p>روی PS5 پیش‌لود از نیمه‌شب محلی ۱۰ نوامبر باز شده. روی Xbox Series X|S هم همان روز. حجم اعلام‌شده حدود ۲۱۲ گیگابایت است؛ بدون جا دانلود گیر می‌کنه.</p>
<p>روی PS5 آنلاک به وقت نیمه‌شب هر کشور است و از نیوزیلند شروع می‌شه. روی Xbox حدود ۱ بامداد به وقت شرق آمریکا در ۱۹ نوامبر. جزئیات ساعت: <a href="/blog/{GTA6_UNLOCK_TIMES_SLUG}">ساعت باز شدن دور دنیا</a>.</p>

<h2>Xbox One چی؟</h2>
<p>نسخهٔ نیتیو روی Xbox One نیست. Xbox Wire نوشته روز لانچ می‌شه از Xbox Cloud Gaming روی One استریم کرد. تنظیمات استریم نزدیک Series S است و خود بازی را جدا باید خریده باشی.</p>
<p>راکستار هدف ۳۰ فریم را برای کنسول‌ها اعلام کرده. روی PS5 Pro هم PSSR و سایه‌های ray-traced آمده. این‌ها ادیشن اکانت ایران را عوض نمی‌کنند.</p>

{_story_frame(
    src='/blog-media/gta6-preload-live-cover.webp',
    alt='آرت رسمی Lock and Load برای شروع پیش‌لود GTA 6',
    caption='پیش‌لود از ۱۰ نوامبر باز است؛ تاریخ عرضه همان ۱۹ نوامبر ۲۰۲۶.',
)}

<p>جعبهٔ فیزیکی: <a href="/blog/{GTA6_CODE_INBOX_SLUG}">فقط کد دانلود</a>. تریلر کوتاه همان روز: <a href="/blog/{GTA6_PRELOAD_TRAILER_SLUG}">Pre-Load Now</a>. اعلان قدیمی‌تر قیمت: <a href="/blog/{GTA6_PRELOAD_PRICE_SLUG}">۱۲ نوامبر، ۷۹٫۹۹ دلار</a>.</p>

<p class="blog-story-punch"><strong>چی قطعیه: پیش‌لود از ۱۰ نوامبر، حدود ۲۱۲ گیگ، PS5 و Series X|S، و آنلاک ۱۹ نوامبر. چی شایعه است: اینکه پیش‌لود یعنی بازی زودتر از ۱۹ نوامبر باز می‌شود.</strong></p>
</section>

{_faq_html([
    (
        'پیش‌لود GTA 6 شروع شده؟',
        'آره؛ از ۱۰ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S برای پیش‌خرید دیجیتال باز است.',
    ),
    (
        'با پیش‌لود زودتر از ۱۹ نوامبر بازی باز می‌شود؟',
        'خیر؛ پیش‌لود فقط دانلود را جلو می‌اندازد. آنلاک همان ۱۹ نوامبر است.',
    ),
    (
        'چقدر جا می‌خواهد؟',
        'حدود ۲۱۲ گیگابایت اعلام شده؛ قبل از شروع دانلود جا آزاد کن.',
    ),
    (
        'روی Xbox One نیتیو هست؟',
        'خیر؛ One فقط از مسیر Cloud Gaming در روز لانچ گفته شده.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PRELOAD_TRAILER_SLUG,
        'title': 'GTA 6 Pre-Load Now trailer has new footage',
        'title_fa': 'تریلر پیش‌لود GTA 6 آمد؛ فوتیج تازه ۳۰ ثانیه‌ای',
        'excerpt_fa': (
            'راکستار ۱۰ نوامبر تریلر Pre-Load Now را داد. حدود ۳۰ ثانیه است، '
            'فوتیج تازه دارد و آهنگ Blood in Your Eyes از Tove Lo روی آن است.'
        ),
        'cover_image': '/blog-media/gta6-preload-trailer-poster.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="تریلر Pre-Load Now برای GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۹ آبان ۱۴۰۵</p>
<p class="blog-lead">راکستار ۱۰ نوامبر (۱۹ آبان) تریلر <strong>Pre-Load Now</strong> را برای <strong>GTA 6</strong> داد. <a href="https://sea.ign.com/grand-theft-auto-vi-rumored-title/251762/gta-6-preload-now-trailer-includes-nearly-30-seconds-of-new-footage-swat-team-nightclub-dancing-and" rel="noopener noreferrer" target="_blank">IGN</a> نوشته حدود ۳۰ ثانیه است و فوتیج تازه‌اش SWAT، کلاب و چند نمای دیگر را نشان می‌دهد.</p>

<p class="blog-story-punch"><strong>پیش‌لود همان روز باز شد و بازی ۱۹ نوامبر می‌آید. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">اکانت قانونی GTA 6</a>. لندینگ: <a href="/landing/gta6">GTA 6 در کورمگا</a>. خود پیش‌لود: <a href="/blog/{GTA6_PRELOAD_LIVE_SLUG}">پیش‌لود شروع شد</a>.</p>

<figure class="blog-video">
<div class="blog-video-frame">
<iframe src="https://www.youtube-nocookie.com/embed/_yl5ELcmugI" title="تریلر Pre-Load Now برای GTA 6" data-poster="/blog-media/gta6-preload-trailer-poster.webp" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe>
</div>
<figcaption>تریلر رسمی Pre-Load Now، ۱۰ نوامبر ۲۰۲۶. <a href="https://www.youtube.com/watch?v=_yl5ELcmugI" rel="noopener noreferrer" target="_blank">یوتیوب راکستار</a></figcaption>
</figure>

<h2>توی این ۳۰ ثانیه چی هست؟</h2>
<p>کات‌های سریع از Jason و Lucia در کلاب، پیست، قایق و یک واحد تاکتیکال دیده می‌شه. Dre'Quan Priest هم لحظه‌ای می‌آد. آهنگ <strong>Blood in Your Eyes</strong> از Tove Lo است و روی <a href="/blog/{GTA6_ALBUM_SLUG}">آلبوم رسمی</a> هم هست.</p>
<p>این تریلر ۴ نیست؛ اسپات کوتاه برای شروع پیش‌لود است. اگه تریلر لانچ ۱۵ اکتبر را می‌خوای، اینجاست: <a href="/blog/{GTA6_LAUNCH_TRAILER_SLUG}">مو بلند Jason و پابند Lucia</a>.</p>

{_story_frame(
    src='/blog-media/gta6-preload-trailer-poster.webp',
    alt='Jason و Lucia داخل کلاب؛ فریم رسمی برای تریلر Pre-Load Now',
    caption='فریم رسمی کلاب. پیش‌لود باز است؛ تاریخ عرضه عوض نشده.',
)}

<p class="blog-story-punch"><strong>چی قطعیه: تریلر ۱۰ نوامبر، حدود ۳۰ ثانیه، آهنگ Tove Lo، و فوتیج تازه داخل همین کات. چی شایعه است: اینکه این تریلر تاریخ ۱۹ نوامبر را جابه‌جا کرده.</strong></p>
</section>

{_faq_html([
    (
        'تریلر Pre-Load Now آمده؟',
        'آره؛ راکستار ۱۰ نوامبر ۲۰۲۶، ۱۹ آبان، منتشرش کرد.',
    ),
    (
        'این همان تریلر لانچ ۱۵ اکتبر است؟',
        'خیر؛ اسپات کوتاه پیش‌لود است. تریلر لانچ جدا بود.',
    ),
    (
        'تاریخ ۱۹ نوامبر عوض شد؟',
        'خیر؛ همان ۱۹ نوامبر ۲۰۲۶ روی PS5 و Xbox Series X|S است.',
    ),
    (
        'آهنگ تریلر چیه؟',
        'Blood in Your Eyes از Tove Lo؛ روی آلبوم رسمی GTA 6 هم هست.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PRESALES_SLUG,
        'title': 'GTA 6 one-billion presale figure is not confirmed',
        'title_fa': 'برآورد یک میلیارد پیش‌فروش GTA 6 تأیید نشد',
        'excerpt_fa': (
            'Zelnick گفته پیش‌فروش از انتظار Take-Two جلوتر است و عدد نداده. '
            'یک میلیارد دلار برآورد Sensor Tower است، نه حرف Rockstar.'
        ),
        'cover_image': '/blog-media/gta6-sensor-tower-estimate-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="برآورد پیش‌فروش GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۲ آبان ۱۴۰۵</p>
<p class="blog-lead">برآورد یک میلیارد دلار پیش‌فروش <strong>GTA 6</strong> را Rockstar تأیید نکرده. Polygon حدود ۱۰ نوامبر از Strauss Zelnick، مدیرعامل Take-Two، نقل کرده پیش‌فروش «خیلی جلوتر از انتظار خودمان» است و عدد نداده.</p>

<p class="blog-story-punch"><strong>عرضه ۱۹ نوامبر روی PS5 و Xbox Series X|S است. این برآورد ادیشن و ظرفیت را عوض نمی‌کند. قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">اکانت قانونی GTA 6</a>. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-sensor-tower-estimate-cover.webp',
    alt='گرافیک مقایسهٔ پیش‌فروش GTA 6 با فروش روز اول GTA 5',
    caption='این گرافیک یک میلیارد را مثل واقعیت نوشته. Rockstar رقم را تأیید نکرده.',
)}

<h2>عدد از کجا آمده؟</h2>
<p>Sensor Tower در ۱۱ و ۱۲ نوامبر برآورد کرده پیش‌فروش از یک میلیارد دلار گذشته و حدود ۱۰٫۳۱ میلیون نسخه بوده، بدون برگشتی. Rockstar و Take-Two این رقم را تأیید نکرده‌اند.</p>
<p>تیتر USA Today یک میلیارد را مثل واقعیت نوشته. پایین همان گزارش، برآورد Sensor Tower است، نه حرف Rockstar.</p>
<p>پیش‌فروش از ۲۵ ژوئن ۲۰۲۶ باز شده. آنلاک همان ۱۹ نوامبر ۲۰۲۶ است و فقط روی PS5 و Xbox Series X|S. نسخهٔ PC همزمان نمی‌آد.</p>

<p class="blog-story-punch"><strong>چی قطعیه: Zelnick گفته پیش‌فروش خیلی جلوتر از انتظار Take-Two است و عدد نداده. چی شایعه است: اینکه Rockstar رقم یک میلیارد دلار را تأیید کرده. عدد مال برآورد Sensor Tower است، حدود ۱۰٫۳۱ میلیون نسخه، بدون برگشتی.</strong></p>
</section>

{_faq_html([
    (
        'Rockstar یا Take-Two رقم یک میلیارد را تأیید کرده‌اند؟',
        'خیر؛ Zelnick عدد نسخه و دلار نداده. یک میلیارد برآورد Sensor Tower است.',
    ),
    (
        'پیش‌فروش از انتظار ناشر بیشتر بوده؟',
        'آره؛ Zelnick حدود ۱۰ نوامبر این را گفته، بدون تعداد نسخه و بدون دلار.',
    ),
    (
        'عدد یک میلیارد از کجاست؟',
        'برآورد Sensor Tower در ۱۱ و ۱۲ نوامبر. حدود ۱۰٫۳۱ میلیون نسخه، بدون برگشتی، و تأیید نشده.',
    ),
    (
        'نسخه PC همزمان می‌آید؟',
        'خیر؛ ۱۹ نوامبر روی PS5 و Xbox Series X|S است.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_LEONIDA_MAP_SLUG,
        'title': 'Leonida map poster leaked from a shop display',
        'title_fa': 'پوستر نقشه Leonida از ویترین فروشگاه لو رفت',
        'excerpt_fa': (
            '۱۲ نوامبر پوستر نقشه Leonida از ویترین Selfridges در منچستر لو رفت. '
            'Rockstar این نقشه را منتشر نکرده و اسم‌ها منطقهٔ تأییدشده نیستند.'
        ),
        'cover_image': '/blog-media/gta6-leonida-map-leak-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="لو رفتن پوستر نقشه Leonida">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۲ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://beebom.com/gta-6-physical-map-collectors-box-leaked/" rel="noopener noreferrer" target="_blank">Beebom</a> نوشته ۱۲ نوامبر (۲۱ آبان) یک کارمند Selfridges در Manchester Exchange Square پوستر نقشهٔ <strong>Leonida</strong> را روی استوری اینستاگرام گذاشته و پاکش کرده. Top5Gaming همان استوری را روی X اسکرین گرفته.</p>

<p class="blog-story-punch"><strong>عرضه ۱۹ نوامبر روی PS5 و Xbox Series X|S است. این پوستر ادیشن و ظرفیت اکانت را عوض نمی‌کند. قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">اکانت قانونی GTA 6</a>. راهنما: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-leonida-map-leak-cover.webp',
    alt='پوستر مصور Leonida با The Sunshine State و Vice City',
    caption='پوستر مصور Leonida که از ویترین بیرون آمده. Rockstar این را رسمی منتشر نکرده.',
)}

<h2>این پوستر دیوار فروشگاه نیست</h2>
<p>GazzaMontana روی X از نقشهٔ تاشده داخل Collector's Box در همان ویترین عکس گرفته و نوشته کسی که آن‌جا کار می‌کند نقشه را باز دیده. Polygon نمایش محتویات جعبهٔ ۳۹۹٫۹۹ دلاری را به رویداد Selfridges وصل کرده. این دلار مال جعبه بیرون از ایران است، نه قیمت اکانت ایران.</p>
<p>Rockstar این نقشه را منتشر نکرده. نسخهٔ فیزیکی معمولی پوستر ندارد. چیزی که از ویترین بیرون آمده همین پوستر مصور Leonida است، با Vice City و تمساح.</p>
<p>این همان <a href="/blog/{GTA6_POSTER_SLUG}">پوستر دیواری فروشگاه بریتانیا</a> در سپتامبر نیست. آن یکی پوستر A1 روی دیوار بود. این یکی برگهٔ داخل جعبهٔ کلکسیون است.</p>

<h2>اسم‌ها برچسب پوسترند</h2>
<p>اسم‌هایی که از روی پوستر خوانده شده، فهرست تأییدشدهٔ Rockstar نیست: Port Gellhorn، Ambrosia، Grassrivers، Lummox County، Moreau، Pelican Valley، Goose Key. Polygon هدر The Goodtime State را نوشته، Cellhorn را با دو ماشین مسابقه به سمت غرب، Cronstown را با یک lowrider و یک موتور به سمت شرق، و Leonard County را شبیه یک شخصیت. Cellhorn و Port Gellhorn را یکی نکن.</p>
<p>Beebom پنج شهرستان بزرگ، ۱۱ جزیره و key، ۱۳ شهر، و نه جای اسم‌دار دیگر از جمله Grassrivers شمرده. Beebom این را نقشهٔ کامل خوانده. Insider Gaming و ComicBook می‌گویند پوستر استایلی است، نه کپی دقیق داخل بازی و نه کل نقشه. VGC هم عکس‌های Selfridges لندن را نسخهٔ استایلی دیده.</p>
<p>اگه نقشهٔ داخل بازی را می‌خوای، این پوستر کافی نیست. Rockstar قبلاً گفته می‌تونی Leonida را فراتر از Vice City بگردی، نقشه حدود سه برابر RDR2 است، و یک کارمند داستان اصلی را حدود ۸۰ ساعت گفته. این‌ها اسم‌های روی پوستر را تأیید نمی‌کنند.</p>

<p class="blog-story-punch"><strong>چی قطعیه: پوستر چاپی کلکسیون از ویترین فروشگاه لو رفته. چی شایعه است: اینکه هر اسم روی پوستر منطقه قابل‌بازیِ تأییدشده است، یا اینکه این همان نقشه داخل بازی است.</strong></p>
</section>

{_faq_html([
    (
        'Rockstar این نقشه را منتشر کرده؟',
        'خیر؛ از ویترین فروشگاه و استوری پاک‌شده بیرون آمده، نه از کانال رسمی.',
    ),
    (
        'جعبه معمولی این پوستر را دارد؟',
        'خیر؛ این پوستر مال Collector’s Box است. جعبهٔ معمولی بازی این برگه را ندارد.',
    ),
    (
        'اسم‌های روی پوستر منطقه قطعی بازی‌اند؟',
        'خیر؛ برچسب همان پوسترند. Rockstar این فهرست را به‌عنوان منطقه قابل‌بازی تأیید نکرده.',
    ),
    (
        'این همان نقشه داخل بازی است؟',
        'خیر؛ Beebom آن را نقشه کامل خوانده. Insider Gaming و ComicBook می‌گویند پوستر استایلی است، نه کپی دقیق و نه کل نقشه.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_KOREA_RATING_SLUG,
        'title': 'GTA 6 was not banned in South Korea',
        'title_fa': 'GTA 6 در کره جنوبی ممنوع نشد؛ رده بزرگسال گرفت',
        'excerpt_fa': (
            'GTA 6 در کره جنوبی ممنوع نشده. ۱۶ اکتبر با ۸ به ۱ رده بزرگسال '
            'گرفته و با همین رده می‌شود فروخت. گیر کار خشونت نبوده.'
        ),
        'cover_image': '/blog-media/gta6-korea-taegeukgi-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="رده GTA 6 در کره جنوبی">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۲ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.ign.com/articles/gta-6-was-almost-refused-rating-in-south-korea" rel="noopener noreferrer" target="_blank">IGN</a> صورت‌جلسه را از Inven آورده؛ Inven آن را ۱۲ نوامبر (۲۱ آبان) منتشر کرده. <strong>GTA 6</strong> در کره جنوبی ممنوع نشده و ۱۶ اکتبر با ۸ به ۱ ردهٔ بزرگسال گرفته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: ممنوع نشده، ۱۶ اکتبر با ۸ به ۱ رده بزرگسال گرفته، و گیر کار برهنگی پس‌زمینه بوده نه خشونت. چی شایعه است: اینکه کره جنوبی فروش را بسته، یا اینکه خشونت و مواد باعث رد بازی شده.</strong></p>
<p class="blog-story-punch"><strong>عرضه ۱۹ نوامبر روی PS5 و Xbox Series X|S است. ردهٔ کره جنوبی ادیشن را عوض نمی‌کند. ظرفیت را مشخص کن و قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">اکانت قانونی GTA 6</a>. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-korea-taegeukgi-cover.webp',
    alt='پرچم کره جنوبی کنار پرچم آمریکا در یک نشست خبری',
    caption='پرچم کره جنوبی. عکس‌های گزارش Inven پرچم نداشت و اسکرین بازی بود.',
)}

<h2>سه جلسه، یک رأی</h2>
<p>درخواست ۱ سپتامبر ثبت شد. جلسهٔ اول ۱۰ سپتامبر ۳ به ۳ مساوی شد؛ ردهٔ بزرگسال در برابر رد طبقه‌بندی. جلسه عقب افتاد و به‌جای رأی، اصلاح پیشنهاد کردند.</p>
<p>بیلد قابل‌بازی تا ۲۸ سپتامبر به‌خاطر امنیت نرسید. جلسهٔ ۲ اکتبر عقب افتاد، چون بازی آن‌قدر بزرگ بود که مطمئن نبودند صحنه‌های مربوط را دیده‌اند. جلسهٔ ۸ اکتبر برگزار نشد.</p>
<p>بررسی نهایی ۱۶ اکتبر ۲۰۲۶ با ۸ به ۱ ردهٔ بزرگسال را گذراند. ممنوع نشده. با همین رده در کره جنوبی قابل فروش است.</p>

<h2>گیر کار خشونت نبود</h2>
<p>هیئت گفته خشونت، جرم و مواد با GTA 5 فرق معنادار نداشته. GTA 5 سال ۲۰۱۳ در کره جنوبی ردهٔ بزرگسال گرفته بود. گیر کار برهنگی مردانهٔ بیرون از زمینه بوده، در پس‌زمینه، نه یک صحنهٔ جنسی.</p>
<p>قبل از رسیدن بیلد، برداشت بعضی اعضا ممکن است از فوتیج لو رفتهٔ Cyberleek آمده باشد؛ یک کلونی برهنه داخل بازی که آدم‌ها ایستاده‌اند، نه صحنهٔ جنسی.</p>
<p>اعضایی که ردهٔ بزرگسال می‌خواستند گفته‌اند این میزان برهنگی خیلی جنسی نیست و صحنه‌های جنسی خودشان پوشش محدودی دارند.</p>
<p>PC Gamer از قول پژوهشگری که بیلد را بازی کرده نوشته این برهنگی بیشتر پس‌زمینهٔ یک مأموریت یک‌باره بوده و به تعامل جنسی نرسیده؛ کات‌سین رابطهٔ Jason و Lucia همان برهنگی تمام‌قد پس‌زمینه را نشان نمی‌دهد.</p>
<p>از سپتامبر ۲۰۲۵ قاعده شل شده تا اگر سکس گرافیکی نباشد، برهنگیِ اشارهٔ جنسی به‌جای رد خودکار بتواند ردهٔ بزرگسال بگیرد. GTA 6 یکی از اولین آزمون‌های این قاعده بود.</p>
</section>

{_faq_html([
    (
        'در کره جنوبی ممنوع شد؟',
        'خیر؛ ۱۶ اکتبر رده بزرگسال گرفت و با همین رده می‌شه فروخت.',
    ),
    (
        'جلسه اول تصمیم گرفت؟',
        'خیر؛ ۱۰ سپتامبر رأی ۳ به ۳ مساوی شد، جلسه عقب افتاد و به‌جای رأی اصلاح پیشنهاد کردند.',
    ),
    (
        'دعوا سر خشونت بود؟',
        'خیر؛ هیئت گفته خشونت، جرم و مواد با GTA 5 فرق معنادار نداشته. گیر کار برهنگی پس‌زمینه بدون صحنه جنسی بود.',
    ),
    (
        'رأی نهایی چی شد؟',
        '۱۶ اکتبر، ۸ به ۱، رده بزرگسال. فروش در کره جنوبی با همین رده آزاد است.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PTO_SURVEY_SLUG,
        'title': '12.5 million US gamers want time off for GTA 6',
        'title_fa': '۱۲٫۵ میلیون گیمر برای GTA 6 مرخصی می‌خواهند',
        'excerpt_fa': (
            'PCMag نوشته ۸ درصد گیمرهای بزرگسال آمریکا برای GTA 6 مرخصی می‌خواهند '
            'یا ساعت را جابه‌جا می‌کنند. همین را حدود ۱۲٫۵ میلیون نفر حساب کرده.'
        ),
        'cover_image': '/blog-media/gta6-pto-controller-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="نظرسنجی مرخصی GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۳ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://au.pcmag.com/games/120852/gta-6-gaming-survey-2026" rel="noopener noreferrer" target="_blank">PCMag</a> ۱۲ نوامبر (۲۱ آبان) نتیجهٔ نظرسنجی YouGov را نوشته: ۸ درصد گیمرهای بزرگسال آمریکا می‌گویند برای <strong>GTA 6</strong> مرخصی می‌گیرند یا ساعت کار و مدرسه را جابه‌جا می‌کنند. PCMag همین را حدود ۱۲٫۵ میلیون نفر حساب کرده.</p>

<p class="blog-story-punch"><strong>عرضه ۲۸ آبان، ۱۹ نوامبر، روی PS5 و Xbox Series X|S است. این نظرسنجی ادیشن و ظرفیت را عوض نمی‌کند. قیمت همان روز را از جدول ببین.</strong></p>
<p>جدول: <a href="/game/ps-gta6">اکانت قانونی GTA 6</a>. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-pto-controller-cover.webp',
    alt='دستهٔ PS5 جلوی کاور GTA 6',
    caption='دستهٔ پلی‌استیشن ۵ جلوی آرت GTA 6. نظرسنجی دربارهٔ مرخصی روز لانچ است.',
)}

<h2>۱۲٫۵ میلیون از کجا آمده؟</h2>
<p>YouGov برای PCMag از ۱ تا ۵ آبان (۲۳ تا ۲۷ اکتبر) آنلاین پرسیده. نمونه ۲٬۰۲۴ بزرگسال آمریکاست و ۱٬۱۵۴ نفرشان گیمر بوده‌اند. رقم‌ها وزن‌دهی شده‌اند تا نمایندهٔ بزرگسال‌های ۱۸ سال به بالا باشند.</p>
<p>از همان گیمرها ۸ درصد گفته‌اند مرخصی می‌گیرند یا ساعت را جابه‌جا می‌کنند. PCMag جمعیت بالای ۱۸ سال آمریکا در ۲۰۲۵ را ۲۶۹ میلیون و ۷۶۳ هزار و ۵۰۹ نفر گرفته، ۵۷٫۰۲ درصد را گیمر حساب کرده و ۸٫۱۵ درصد همین گروه را گذاشته روی مرخصی. حاصل ۱۲٬۵۳۶٬۲۶۱ نفر است و تیتر را ۱۲٫۵ میلیون کرده.</p>
<p>از همین ۸ درصد، ۳ درصد دو روز یا بیشتر می‌خواهند، ۳ درصد یک روز کامل، و ۲ درصد نصف روز یا جابه‌جایی ساعت. ۱۳ درصد نسل زد گفته‌اند برنامه را عوض می‌کنند. مردها ۹ درصد و زن‌ها ۷ درصد.</p>

<h2>بقیه مرخصی نمی‌گیرند</h2>
<p>۱۴ درصد گیمرها گفته‌اند بازی را توی برنامهٔ عادی جا می‌دهند. ۴ درصد شب‌ها و آخر هفته را خالی می‌کنند، بدون مرخصی. ۶۸ درصد بزرگسال‌های آمریکا گفته‌اند روز عرضه اصلاً بازی نمی‌کنند.</p>
<p>۷ درصد گیمرها گفته‌اند برای این بازی، یا یک عرضهٔ بزرگ مثل آن، دستگاه را عوض می‌کنند. خود بازی فقط روی PS5 و Xbox Series X|S می‌آد. نسخهٔ PC همزمان نیست.</p>
<p>این همان <a href="/blog/khabar-gta-6-merkhasi-artesh-amerika">مرخصی ارتش آمریکا</a> نیست. آن یکی یادداشت یک یگان بود. این نظرسنجی غیرنظامی است و مرخصی ثبت‌شده نیست. فروش روز اول هم نیست. برآورد یک میلیارد پیش‌فروش را Rockstar تأیید نکرده: <a href="/blog/{GTA6_PRESALES_SLUG}">همان مطلب</a>.</p>

<p class="blog-story-punch"><strong>چی قطعیه: YouGov از ۲۳ تا ۲۷ اکتبر پرسیده، ۸ درصد گیمرهای نمونه مرخصی یا جابه‌جایی ساعت گفته‌اند، و PCMag آن را ۱۲٬۵۳۶٬۲۶۱ نفر حساب کرده. چی شایعه است: اینکه ۱۲٫۵ میلیون مرخصی قطعی ثبت شده، یا اینکه این رقم فروش روز اول است.</strong></p>
</section>

{_faq_html([
    (
        '۱۲٫۵ میلیون نفر مرخصی‌شان قطعی است؟',
        'خیر؛ این قصد اعلام‌شده در نظرسنجی است، نه مرخصی ثبت‌شده.',
    ),
    (
        'نظرسنجی فقط آمریکا است؟',
        'آره؛ نمونه ۲٬۰۲۴ بزرگسال آمریکاست و ۱٬۱۵۴ نفرشان گیمر بوده‌اند.',
    ),
    (
        'نسل زد بیشتر مرخصی می‌خواهد؟',
        'آره؛ ۱۳ درصد نسل زد، در برابر ۸ درصد کل گیمرهای نمونه.',
    ),
    (
        'این همان خبر مرخصی ارتش است؟',
        'خیر؛ آن یکی یادداشت یک یگان ارتش است. این نظرسنجی PCMag از غیرنظامی‌هاست.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_KURTAJ_PLEA_SLUG,
        'title': 'GTA 6 2022 leaker pleads guilty in London',
        'title_fa': 'هکر لیک ۲۰۲۲ GTA 6 در دادگاه لندن اقرار کرد',
        'excerpt_fa': (
            'Arion Kurtaj دوشنبه ۲۵ آبان در دادگاه لندن به اتهام‌های لیک GTA 6 اقرار کرد. '
            'حکم یکشنبه ۲ آذر است و لانچ سر جایش می‌ماند.'
        ),
        'cover_image': '/blog-media/gta6-london-court-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="اقرار هکر لیک GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۶ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.polygon.com/gta-6-leak-guilty-plead-arion-kurtaj-rockstar-uber-hack-nov-2026/" rel="noopener noreferrer" target="_blank">Polygon</a> دوشنبه ۲۵ آبان نوشته <strong>Arion Kurtaj</strong>، همان که سال ۲۰۲۲ حدود ۵۰ دقیقه گیم‌پلی <strong>GTA 6</strong> را پخش کرد، در دادگاه لندن به همهٔ اتهام‌ها اقرار کرد. حکم یکشنبه ۲ آذر است.</p>

<p class="blog-story-punch"><strong>لانچ پنج‌شنبه ۲۸ آبان سر جایش است. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. با این خبر تاریخ عوض نمی‌شه.</p>

{_story_frame(
    src='/blog-media/gta6-london-court-cover.webp',
    alt='نمای ساختمان Old Bailey، دادگاه جنایی مرکزی لندن',
    caption='نمای Old Bailey در لندن. عکس از Bill Henderson، مجوز CC BY-SA 2.0. شعبهٔ این جلسه اعلام نشده.',
)}

<h2>پروندهٔ ۲۰۲۲ است</h2>
<p>حالا ۲۱ سالش است و آن موقع نوجوان بود. اتهام‌ها کار غیرمجاز با کامپیوتر، کلاهبرداری، دسترسی عمدی به داده، و داشتن موبایل داخل زندان است. سال ۲۰۲۳ برای محاکمه آماده تشخیص داده نشد، حدود دو سال در بیمارستان امن ماند، سال ۲۰۲۵ دوباره ارزیابی شد و رفت زندان. دادستانی داشتن همان موبایل را تأیید کرده.</p>
<p>Robert Hutchinson، دادستان ویژه، نوشته: «جرمش حساب‌شده بود. حتی بعد از اتهام‌های سنگین هم سازمان‌ها را هدف گرفت و به آسیبی که می‌زد و به قانون بی‌توجه ماند.»</p>
<p>به گروه Lapsus$ وصل است و اتهامش ۱۰ میلیون پوند خسارت را هم شامل می‌شود. این رقم هنوز حکم دادگاه نیست. دسترسی‌اش به سورس بازی هم معلوم نیست.</p>

<p class="blog-story-punch"><strong>چی قطعیه: اقرار دوشنبه ۲۵ آبان در لندن، و جلسهٔ حکم یکشنبه ۲ آذر. چی شایعه است: عقب افتادن لانچ، یا اینکه سورس بازی هنوز دست اوست.</strong></p>
</section>

{_faq_html([
    (
        'اقرار کرده؟',
        'آره؛ دوشنبه ۲۵ آبان در لندن، روی همهٔ اتهام‌ها.',
    ),
    (
        'لانچ عقب می‌افتد؟',
        'خیر؛ همان پنج‌شنبه ۲۸ آبان روی PS5 و Xbox Series X|S است.',
    ),
    (
        'حکم کی است؟',
        'یکشنبه ۲ آذر، چهار روز بعد از باز شدن بازی.',
    ),
    (
        'دسترسی‌اش به سورس معلوم است؟',
        'خیر؛ معلوم نیست سورس هنوز دستش باشد.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_METASCORE_SLUG,
        'title': 'GTA 6 metascore is 99 and leads the all-time list',
        'title_fa': 'GTA 6 با امتیاز ۹۹ صدر جدول متاکریتیک شد',
        'excerpt_fa': (
            'Polygon متاسکور Metacritic را ۹۹ نوشته. فهرست همهٔ دوران این بازی را '
            'اول گذاشته، هم‌عدد با Ocarina of Time.'
        ),
        'cover_image': '/blog-media/gta6-metacritic-99-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="امتیاز متاکریتیک GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲۸ آبان ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.polygon.com/gta-6-review-roundup/" rel="noopener noreferrer" target="_blank">Polygon</a> دوشنبه ۲۷ آبان نوشته متاسکور <strong>GTA 6</strong> روی Metacritic شده ۹۹. فهرست همهٔ دوران همان سایت این بازی را اول گذاشته، هم‌عدد با Ocarina of Time سال ۱۹۹۸.</p>

<p class="blog-story-punch"><strong>بازی از ۲۸ آبان روی PS5 و Xbox Series X|S باز است. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. این امتیاز ادیشن را عوض نمی‌کنه.</p>

{_story_frame(
    src='/blog-media/gta6-metacritic-99-cover.webp',
    alt='کارت ۹۹ برای امتیاز متاکریتیک GTA 6',
    caption='کارت امتیاز کورمگا برای متاسکور ۹۹. اسکرین‌شات صفحهٔ Metacritic نیست.',
)}

<h2>۹۹ یعنی چی</h2>
<p>GTA 5 و Red Dead Redemption 2 روی Metacritic هر دو ۹۷ بودند. OpenCritic برای GTA 6 عدد ۹۸ را نوشته. IGN به بازی ۱۰ از ۱۰ داده و Luke Reilly گفته: «یکی از چشمگیرترین بازی‌هایی که تا حالا ساخته شده.»</p>

{_story_frame(
    src='/blog-media/gta6-metacritic-99-page.webp',
    alt='صفحهٔ Metacritic برای GTA 6 با متاسکور ۹۹ از ۱۴۷ نقد',
    caption='صفحهٔ Metacritic در ۲۸ آبان: متاسکور ۹۹ از ۱۴۷ نقد. امتیاز کاربران هنوز در دسترس نیست.',
)}

<p>همین صفحه ۱۴۷ نقد منتقد را پای ۹۹ نوشته. امتیاز کاربران را خالی گذاشته. همه ۱۰ از ۱۰ نداده‌اند. ScreenHub چهار ستاره از پنج داده و گفته شروع بازی کند است. عدد ۹۹ میانگین همین نقدهاست و تا وقتی نقد تازه بیاید می‌تواند تکان بخورد.</p>

<p class="blog-story-punch"><strong>چی قطعیه: متاسکور ۹۹ از ۱۴۷ نقد، رتبهٔ اول فهرست همهٔ دوران Metacritic، و ۹۷ برای GTA 5 و Red Dead Redemption 2. چی شایعه است: اینکه امتیاز کاربران هم ۹۹ است، یا اینکه این عدد تا آخر هفته جابه‌جا نمی‌شود.</strong></p>
</section>

{_faq_html([
    (
        'امتیاز ۹۹ است؟',
        'آره؛ Polygon متاسکور Metacritic را ۹۹ نوشته و فهرست همهٔ دوران این بازی را اول گذاشته.',
    ),
    (
        'از GTA 5 بالاتر است؟',
        'آره؛ GTA 5 و Red Dead Redemption 2 روی Metacritic هر دو ۹۷ بودند.',
    ),
    (
        'امتیاز بازیکن‌ها هم ۹۹ است؟',
        'خیر؛ Metacritic نوشته نقد کاربران هنوز در دسترس نیست.',
    ),
    (
        'بازی منتشر شده؟',
        'آره؛ از ۲۸ آبان، ۱۹ نوامبر، روی PS5 و Xbox Series X|S.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_WEEKEND_SALES_SLUG,
        'title': 'Alinea estimates 44.9 million GTA 6 copies through the first weekend',
        'title_fa': 'برآورد آخر هفته GTA 6 به ۴۴٫۹ میلیون نسخه رسید',
        'excerpt_fa': (
            'GameSpot برآورد Alinea را ۴۴٫۹ میلیون نسخه و حدود ۴ میلیارد دلار نوشته. '
            'راکستار این عدد را تأیید نکرده.'
        ),
        'cover_image': '/blog-media/gta6-side-race.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="برآورد فروش آخر هفته GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.gamespot.com/articles/gta-6-is-approaching-an-absurd-new-sales-milestone-report-says/" rel="noopener noreferrer" target="_blank">GameSpot</a> دوشنبه ۲ آذر برآورد Alinea Analytics را نوشته: تا آخر یکشنبه ۱ آذر، <strong>GTA 6</strong> حدود ۴۴٫۹ میلیون نسخه و حدود ۴ میلیارد دلار. راکستار این عدد را تأیید نکرده.</p>

<p class="blog-story-punch"><strong>ادیشن و ظرفیت همان استاندارد و آلتیمیت است. قیمت تومان را از جدول همان روز ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. این برآورد ادیشن را عوض نمی‌کنه.</p>

{_story_frame(
    src='/blog-media/gta6-side-race.webp',
    alt='ماشین‌ها در یک مسابقهٔ خیابانی GTA 6',
    caption='فریم رسمی تریلر. نمودار فروش نیست.',
)}

<h2>عدد شرکت جدا از برآورد است</h2>
<p>Take-Two گفته ۳۲٫۵ میلیون پیش‌خرید ثبت شده و فروش روز اول ۳٫۷۹ میلیارد دلار بوده. GameSpot این دو عدد را از حرف شرکت آورده. ۴۴٫۹ میلیون نسخه و حدود ۴ میلیارد دلار مال Alinea است، نه بیانیهٔ راکستار.</p>
<p>همان برآورد می‌گوید ۳۳٫۷ میلیون نسخه روی PS5 بوده، یعنی ۷۵٫۱ درصد، و ۱۱٫۲ میلیون روی Xbox، یعنی ۲۴٫۹ درصد. یکشنبه ۱ آذر حدود ۴۰٫۸ میلیون نفر وارد بازی شده‌اند و حدود ۷۶ درصدشان روی PS5 بوده‌اند. حدود ۹ میلیون نفر، نزدیک ۲۰ درصد، بیشتر از ۲۰ ساعت بازی کرده‌اند. این تعداد بازیکن است، نه تعداد نسخه.</p>
<p>نسخهٔ PC هنوز اعلام نشده. این برآورد فقط PS5 و Xbox Series X|S را شمرده.</p>

<p class="blog-story-punch"><strong>چی قطعیه: ۳۲٫۵ میلیون پیش‌خرید و ۳٫۷۹ میلیارد دلار روز اول، هر دو از Take-Two. چی شایعه است: اینکه ۴۴٫۹ میلیون نسخه یا حدود ۴ میلیارد دلار را خود راکستار گفته.</strong></p>
</section>

{_faq_html([
    (
        'راکستار ۴۴٫۹ میلیون را تأیید کرده؟',
        'خیر؛ این برآورد Alinea است. GameSpot نوشته راکستار و Take-Two این عدد آخر هفته را نداده‌اند.',
    ),
    (
        'پیش‌خرید رسمی چند تا بوده؟',
        'Take-Two گفته ۳۲٫۵ میلیون پیش‌خرید، و فروش روز اول ۳٫۷۹ میلیارد دلار.',
    ),
    (
        'بیشتر روی کدام کنسول بوده؟',
        'برآورد Alinea می‌گوید ۷۵٫۱ درصد روی PS5 و ۲۴٫۹ درصد روی Xbox.',
    ),
    (
        'همزمان برای PC آمده؟',
        'خیر؛ راکستار تاریخ PC را اعلام نکرده و این برآورد PC را نشمرده.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PS_LAUNCH_SLUG,
        'title': 'GTA 6 is the biggest launch in PlayStation history',
        'title_fa': 'GTA 6 بزرگ‌ترین لانچ تاریخ PlayStation شد',
        'excerpt_fa': (
            'پلی‌استیشن بلاگ نوشته GTA 6 بزرگ‌ترین لانچ تاریخ پلی‌استیشن است. '
            '۳۹ میلیون بازیکن یکتا روی PS5، نه ۳۹ میلیون نسخه.'
        ),
        'cover_image': '/blog-media/gta6-side-club.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="بزرگ‌ترین لانچ تاریخ PlayStation">
<p class="blog-story-kicker">خبر · GTA 6 · ۲ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://blog.playstation.com/2026/11/23/thank-you-for-making-grand-theft-auto-vi-the-biggest-launch-in-playstation-history/" rel="noopener noreferrer" target="_blank">PlayStation Blog</a> دوشنبه ۲ آذر نوشته <strong>GTA 6</strong> بزرگ‌ترین لانچ تاریخ PlayStation شده. عددها مال دادهٔ داخلی سونی از ۲۸ آبان تا ۱ آذر است.</p>

<p class="blog-story-punch"><strong>۳۹ میلیون بازیکن یکتا روی PS5. جمع ساعت بازی ۶۸۳ میلیون. میانگین هر نفر ۱۷٫۴ ساعت.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. این آمار ادیشن را عوض نمی‌کنه.</p>

{_story_frame(
    src='/blog-media/gta6-side-club.webp',
    alt='فضای داخلی یک کلاب در GTA 6',
    caption='فریم رسمی تریلر. نمودار سونی نیست.',
)}

<h2>سونی چه گفته</h2>
<p>همان پست نوشته این بازی رکورد هم‌زمان‌ترین بازیکن‌های تاریخ PlayStation را زده، از بازی آنلاین رایگان تا تک‌نفره. از زمان لانچ، GTA 6 اولین بازی ۷۰ درصد کنسول‌های PS5 تازه‌وصل‌شده بوده. سونی نوشته آن روز بیشترین PS5 تازه‌وصل‌شده از زمان عرضهٔ کنسول بوده، غیر از تعطیلات آخر سال.</p>
<p>۳۹ میلیون یعنی بازیکن یکتا که بازی را روی PS5 باز کرده‌اند، نه ۳۹ میلیون نسخهٔ فروخته‌شده. یک اکانت می‌تواند دست چند نفر باشد و یک نفر هم می‌تواند بیشتر از یک‌بار شمرده نشود. عدد نسخه را این پست نداده.</p>

<p class="blog-story-punch"><strong>چی قطعیه: همین عددهای پلی‌استیشن بلاگ برای بازهٔ ۲۸ آبان تا ۱ آذر. چی شایعه است: اینکه ۳۹ میلیون یعنی ۳۹ میلیون نسخهٔ فروخته‌شده.</strong></p>
</section>

{_faq_html([
    (
        '۳۹ میلیون یعنی نسخه؟',
        'خیر؛ سونی نوشته ۳۹ میلیون بازیکن یکتا روی PS5، نه ۳۹ میلیون نسخه.',
    ),
    (
        'بزرگ‌ترین لانچ پلی‌استیشن است؟',
        'آره؛ خود پلی‌استیشن بلاگ این را نوشته.',
    ),
    (
        'هر نفر چند ساعت بازی کرده؟',
        'سونی میانگین ۱۷٫۴ ساعت نوشته و جمع ساعت‌ها را ۶۸۳ میلیون.',
    ),
    (
        'این عدد Xbox را هم شامل می‌شود؟',
        'خیر؛ این پست فقط دادهٔ PlayStation است.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PATCH_SLUG,
        'title': 'The first GTA 6 update fixes crashes and a stuck Wanted level',
        'title_fa': 'آپدیت اول GTA 6 کرش و Wanted را درست کرد',
        'excerpt_fa': (
            'آپدیت ۰۱٫۰۰۲٫۰۰۲ کرش، آب‌وهوا، سیو، تماس، Wanted، ددلیفت و کیسهٔ فروش را درست می‌کند. '
            'محتوای تازه ندارد.'
        ),
        'cover_image': '/blog-media/gta6-side-gym.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="آپدیت اول GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۲ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.polygon.com/gta-6-update-today-ver-01002002-where-is-ps5-xbox-download-size-patch-notes/" rel="noopener noreferrer" target="_blank">Polygon</a> دوشنبه ۲ آذر نوت راکستار برای آپدیت <strong>GTA 6</strong> نسخهٔ ۰۱٫۰۰۲٫۰۰۲ را نوشته. محتوای تازه داخلش نیست.</p>

<p class="blog-story-punch"><strong>هفت درست‌کردن است، نه حالت تازه. کرش، آب‌وهوا، سیو خودکار، تماس داستانی، Wanted، میلهٔ ددلیفت باشگاه، و کیسه‌ای که پارتنر برای فروش نمی‌داد.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. این آپدیت ادیشن را عوض نمی‌کنه.</p>

{_story_frame(
    src='/blog-media/gta6-side-gym.webp',
    alt='باشگاه و میلهٔ ددلیفت در GTA 6',
    caption='فریم رسمی باشگاه. یکی از درست‌کردن‌ها همین میلهٔ ددلیفت است.',
)}

<h2>حجم و پخش آپدیت</h2>
<p>Polygon حجم را روی PS5 حدود ۶۰۳٫۸ مگابایت و روی Xbox حدود ۱٫۶ گیگابایت نوشته. پخش مرحله‌ای است. اگه دوشنبه ۲ آذر چیزی برای دانلود نبود، یعنی هنوز به نوبت آن کنسول نرسیده، نه اینکه آپدیت کنسل شده.</p>
<p>تماس‌هایی که داستان را جلو می‌بردند یا مأموریت را باز می‌کردند برای بعضی‌ها نمی‌آمد. Wanted هم گیر می‌کرد و پلیس ول نمی‌کرد. سیو خودکار درست کار نمی‌کرد و آب‌وهوا ساعت‌ها عوض نمی‌شد. نوت راکستار همین‌ها را جزو درست‌کردن‌ها گذاشته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: همین هفت مورد در نوت راکستار، بدون محتوای تازه. چی شایعه است: اینکه این آپدیت حالت ۶۰ فریم یا محتوای تازه آورده.</strong></p>
</section>

{_faq_html([
    (
        'محتوای تازه دارد؟',
        'خیر؛ نوت راکستار فقط همین درست‌کردن‌ها را فهرست کرده.',
    ),
    (
        'Wanted درست شده؟',
        'آره؛ راکستار نوشته مشکلی که نمی‌شد Wanted را از دست داد درست شده.',
    ),
    (
        'حجم دانلود چقدر است؟',
        'Polygon حدود ۶۰۳٫۸ مگابایت برای PS5 و حدود ۱٫۶ گیگابایت برای Xbox نوشته.',
    ),
    (
        'حالت ۶۰ فریم آمده؟',
        'خیر؛ این آپدیت حالت تازه و محتوای تازه ندارد.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_XBOX_LEAK_SLUG,
        'title': 'The leaked GTA 6 Xbox build still does not play on PC',
        'title_fa': 'بیلد لیک‌شده GTA 6 روی PC هنوز بازی نمی‌شود',
        'excerpt_fa': (
            'GameSpot نوشته بیلد ایکس‌باکس روی PC تا صفحهٔ سیاه می‌آید. '
            'راکستار تاریخ PC اعلام نکرده.'
        ),
        'cover_image': '/blog-media/gta6-side-tv.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="بیلد لیک‌شده GTA 6 روی PC">
<p class="blog-story-kicker">خبر · GTA 6 · ۳ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.gamespot.com/articles/gta-6-hacker-releases-full-xbox-build-and-pc-modders-are-already-trying-to-get-it-running/" rel="noopener noreferrer" target="_blank">GameSpot</a> سه‌شنبه ۳ آذر نوشته بیلد ایکس‌باکس <strong>GTA 6</strong> روی PC تا روشن شدن می‌آید و بعد صفحه سیاه می‌شود. راکستار تاریخ PC را اعلام نکرده.</p>

<p class="blog-story-punch"><strong>نسخهٔ قانونی هنوز PS5 و Xbox Series X|S است. این خبر ادیشن و ظرفیت را عوض نمی‌کند. قیمت را از جدول همان روز ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-side-tv.webp',
    alt='قاب تلویزیون در یک صحنهٔ رسمی GTA 6',
    caption='فریم رسمی تریلر. اسکرین‌شات آن بیلد نیست.',
)}

<h2>روشن شدن با بازی کردن یکی نیست</h2>
<p>GameSpot از فوتیج دیسکورد Project Leonida نوشته بازی روی PC بالا می‌آید و کمی بعد صفحه سیاه می‌شود. گروه گفته تا یک هفته بیلد قابل‌بازی آماده می‌شود. این حرف خود گروه است، نه قول راکستار. روشن شدن صفحه با تمام شدن بازی یکی نیست.</p>
<p>همان گزارش نوشته Cyberleek قبلاً این انتشار را به یک میم‌کوین وصل کرده و در اوت و اکتبر پولش را بیرون کشیده. تاریخ PC را راکستار نداده. اینکه این خبر تاریخ PC را جلو بیندازد شایعه است.</p>

<p class="blog-story-punch"><strong>چی قطعیه: گزارش GameSpot از بیلد ایکس‌باکس و صفحهٔ سیاه بعد از روشن شدن. چی شایعه است: بیلد قابل‌بازی روی PC، یا اینکه راکستار به‌خاطر این خبر تاریخ PC را عوض کرده.</strong></p>
</section>

{_faq_html([
    (
        'روی PC بازی می‌شود؟',
        'خیر؛ GameSpot نوشته بعد از روشن شدن صفحه سیاه می‌شود و هنوز بازی نمی‌شود.',
    ),
    (
        'راکستار تاریخ PC اعلام کرده؟',
        'خیر؛ تا این گزارش تاریخ نسخهٔ PC را نداده.',
    ),
    (
        'این خبر تاریخ PC را جلو انداخت؟',
        'خیر؛ این برداشت گزارش است، نه اعلام راکستار.',
    ),
    (
        'نسخهٔ قانونی کجاست؟',
        'روی PS5 و Xbox Series X|S. قیمت را از جدول همان روز ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_WEEK1_SALES_SLUG,
        'title': 'Alinea estimates 53 million GTA 6 copies in week one',
        'title_fa': 'فروش هفته اول GTA 6 به برآورد ۵۳ میلیون نسخه رسید',
        'excerpt_fa': (
            'برآورد Alinea برای هفتهٔ اول GTA 6 به ۵۳ میلیون نسخه و ۴٫۷ میلیارد دلار رسیده. '
            'راکستار این عدد را تأیید نکرده.'
        ),
        'cover_image': '/blog-media/gta6-week1-53m-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="برآورد فروش هفته اول GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۶ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://alineaanalytics.substack.com/p/grand-theft-auto-6-a-week-in" rel="noopener noreferrer" target="_blank">Alinea Analytics</a> جمعه ۶ آذر نوشته برآورد فروش <strong>GTA 6</strong> بعد از یک هفته به ۵۳ میلیون نسخه و ۴٫۷ میلیارد دلار درآمد خام رسیده. این عدد برآورد مستقل است و راکستار یا Take-Two آن را تأیید نکرده‌اند.</p>

<p class="blog-story-punch"><strong>ادیشن و ظرفیت همان استاندارد و آلتیمیت روی کنسول است. قیمت همان روز را از جدول فروشگاه‌ها ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. این آمار ادیشن یا قیمت دلاری را عوض نمی‌کنه.</p>

{_story_frame(
    src='/blog-media/gta6-week1-53m-cover.webp',
    alt='کارت برآورد ۵۳ میلیون نسخه هفته اول GTA 6 با سهم ۷۵٫۷ درصد PS5 و ۲۴٫۳ درصد Xbox',
    caption='کارت آمار کورمگا برای برآورد ۶ آذر Alinea. بیانیهٔ رسمی راکستار نیست.',
)}

<h2>عدد رسمی جدا از برآورد هفتهٔ اول است</h2>
<p>قبلاً Take-Two دو عدد رسمی داده بود: ۳۲٫۵ میلیون پیش‌خرید و ۳٫۷۹ میلیارد دلار فروش روز اول. در مقابل، ۵۳ میلیون نسخه و ۴٫۷ میلیارد دلار مال گزارش ۲۷ نوامبر Alinea است و درآمد خام فروش نسخه حساب می‌شه، نه سود خالص شرکت بعد از سهم فروشگاه‌ها و هزینهٔ ساخت.</p>
<p>برآورد Alinea سهم PS5 را ۷۵٫۷ درصد و سهم Xbox را ۱۳ میلیون نسخه، یعنی ۲۴٫۳ درصد، نوشته. همان گزارش می‌گوید سهم Xbox از ۲۵٫۸ درصد در ۲۱ نوامبر و ۲۵٫۲ درصد در ۲۲ نوامبر کمی پایین‌تر آمده. آمریکا ۳۳٫۵ درصد فروش PS5 را داشته، نزدیک ۷ میلیون نفر بالای ۵۰ ساعت و حدود ۲۵۰ هزار نفر بالای ۱۰۰ ساعت بازی کرده‌اند.</p>
<p>کل این برآورد فقط PS5 و Xbox Series X|S را می‌شمارد و نسخهٔ PC هنوز اعلام نشده. مقایسه با عدد چند روز قبل را در <a href="/blog/خبر-gta-6-برآورد-فروش-آخر-هفته">خبر ۴۴٫۹ میلیون نسخهٔ آخر هفته</a> ببین.</p>

<p class="blog-story-punch"><strong>چی قطعیه: ۳۲٫۵ میلیون پیش‌خرید و ۳٫۷۹ میلیارد دلار روز اول از Take-Two، و انتشار گزارش ۵۳ میلیونی توسط Alinea در ۶ آذر. چی شایعه است: اینکه راکستار ۵۳ میلیون نسخه را رسمی اعلام کرده یا ۴٫۷ میلیارد دلار سود خالص شرکت است.</strong></p>
</section>

{_faq_html([
    (
        'راکستار ۵۳ میلیون نسخه را تأیید کرده؟',
        'خیر؛ این عدد برآورد مستقل Alinea در ۶ آذر است و بیانیهٔ رسمی راکستار یا Take-Two نیست.',
    ),
    (
        'سهم PS5 از Xbox بیشتر بوده؟',
        'آره؛ برآورد Alinea سهم PS5 را ۷۵٫۷ درصد و سهم Xbox را ۲۴٫۳ درصد (حدود ۱۳ میلیون نسخه) نوشته.',
    ),
    (
        '۴٫۷ میلیارد دلار سود خالص راکستار است؟',
        'خیر؛ این برآورد درآمد خام فروش نسخه است، نه سود خالص شرکت.',
    ),
    (
        'نسخهٔ PC توی این ۵۳ میلیون هست؟',
        'خیر؛ راکستار تاریخ PC را اعلام نکرده و این برآورد فقط PS5 و Xbox Series X|S را شمرده.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PC_FAKE_60FPS_SLUG,
        'title': 'Fake GTA 6 PC ports on GitHub spread malware and 60 FPS clip is a cutscene',
        'title_fa': 'پورت جعلی PC بازی GTA 6 بدافزار بود؛ ۶۰ فریم واقعی نیست',
        'excerpt_fa': (
            'دو ریپوی جعلی GTA 6 روی GitHub با بدافزار حذف شدند. '
            'عدد ۶۰ فریم هم مال یک سینماتیک بوده و گیم‌پلی غیررسمی حدود ۲۰ فریم است.'
        ),
        'cover_image': '/blog-media/gta6-pc-malware-60fps-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="پورت جعلی PC و بدافزار GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۶ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.clubic.com/actualite-641485-gta-6-sur-pc-deux-faux-portages-piegeaient-les-joueurs-sur-github.html" rel="noopener noreferrer" target="_blank">Clubic</a> جمعه ۶ آذر از گزارش Bitdefender نوشته دو ریپوی جعلی GitHub با وعدهٔ <strong>GTA 6</strong> روی ویندوز بدافزار پخش می‌کردند و بعد از گزارش حذف شدند. هم‌زمان <a href="https://www.01net.com/actualites/gta-6-sur-pc-les-60-fps-sont-atteints-mais-il-y-a-un-gros-probleme.html" rel="noopener noreferrer" target="_blank">01net</a> نوشته عدد ۶۰ فریم فقط روی یک سینماتیک بوده، نه گیم‌پلی.</p>

<p class="blog-story-punch"><strong>نسخهٔ قانونی GTA 6 فقط روی PS5 و Xbox Series X|S است. ادیشن و ظرفیت را مشخص کن و قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. سراغ پورت غیررسمی ویندوز نرو؛ نسخهٔ رسمی PC تاریخ ندارد.</p>

{_story_frame(
    src='/blog-media/gta6-pc-malware-60fps-cover.webp',
    alt='کارت هشدار کورمگا درباره دو ریپوی بدافزار GitHub و فریم واقعی حدود ۲۰ فریم در گیم‌پلی غیررسمی GTA 6',
    caption='کارت هشدار کورمگا دربارهٔ ریپوهای جعلی GitHub و تست فریم غیررسمی. اسکرین‌شات بیلد نیست.',
)}

<h2>تلهٔ بدافزار روی GitHub</h2>
<p>Clubic نوشته یکی از دو صفحه وعدهٔ نسخهٔ کامل بدون لانچر می‌داد و دومی خودش را پورت کامیونیتی جا می‌زد. هر دو از کاربر می‌خواستند یک دستور را با دسترسی ادمین در ویندوز اجرا کند تا اسکریپت از راه دور دانلود و اجرا بشه. Bitdefender این تله را از نوع ClickFix خوانده و هدفش را سرقت اطلاعات می‌داند. خلاصه ظاهر مرتب صفحه هیچ تضمینی نمی‌کنه.</p>
<p>از آن طرف <a href="https://www.ign.com/articles/despite-take-two-takedown-vibecoding-teen-behind-nuked-gta-6-pc-port-project-leonida-vows-to-continue" rel="noopener noreferrer" target="_blank">IGN</a> در ۶ آذر نوشته نوجوان ۱۵ سالهٔ پروژهٔ Leonida با نام NotRexed بعد از اخطار Take-Two و حذف ریپوها دوباره گفته پروژه نمرده. Clubic کل ریپوهای حذف‌شدهٔ این موج را ۳٬۰۰۷ مورد نوشته.</p>

<h2>۶۰ فریم و ۱۲۰ فریم از کجا آمد</h2>
<p>01net دقیق تفکیک کرده: عدد ۶۰ فریم در بیلد غیررسمی فقط وسط یک سینماتیک بازجویی کم‌بار بوده و در صحنه‌های شلوغ‌تر بین ۴۴ تا ۵۶ فریم و موقع تغییر نما تا ۳۱ فریم پایین آمده. وسط گیم‌پلی واقعی، یک تست ۳۰ دقیقه‌ای قایق با RTX 4090 روی پروفایل سبک Series S میانهٔ ۲۱٫۶ فریم داده و پروژهٔ دیگری در خیابان حدود ۲۲ فریم گرفته.</p>
<p>ویدیوی ۴K و ۱۲۰ فریم هم که در ایکس وایرال شد، اجرای مستقیم روی PC نبود؛ بازی روی کنسول اجرا می‌شده و تصویرش روی کامپیوتر با تولید فریم مصنوعی نمایش داده شده. سابقهٔ همین ماجرا در <a href="/blog/خبر-gta-6-بیلد-ایکس-باکس-روی-pc-بازی-نمی-شود">خبر بیلد ایکس‌باکس روی PC</a> هست.</p>

<p class="blog-story-punch"><strong>چی قطعیه: حذف ۲ ریپوی جعلی بدافزار از GitHub پس از گزارش Bitdefender، و محدود بودن ۶۰ فریم به یک سینماتیک در برابر حدود ۲۱ تا ۲۲ فریم گیم‌پلی غیررسمی. چی شایعه است: پورت آمادهٔ ۶۰ یا ۱۲۰ فریم برای PC، یا اعلام تاریخ PC از طرف راکستار.</strong></p>
</section>

{_faq_html([
    (
        'GTA 6 با ۶۰ فریم روی PC قابل بازی شده؟',
        'خیر؛ 01net نوشته ۶۰ فریم فقط روی یک سینماتیک کم‌بار بوده و تست‌های گیم‌پلی غیررسمی حدود ۲۱ تا ۲۲ فریم است.',
    ),
    (
        'ویدیوی ۱۲۰ فریم PC واقعی بوده؟',
        'خیر؛ 01net نوشته بازی روی کنسول اجرا می‌شده و فقط تصویرش روی PC با فریم‌سازی نمایش داده شده.',
    ),
    (
        'دو ریپوی جعلی GitHub واقعاً بدافزار بودند؟',
        'آره؛ Clubic از گزارش Bitdefender نوشته هر دو صفحه با ترفند ClickFix دستور ادمین می‌گرفتند و GitHub حذفشان کرد.',
    ),
    (
        'راکستار تاریخ نسخهٔ PC را اعلام کرده؟',
        'خیر؛ تا ۶ آذر نسخهٔ رسمی فقط روی PS5 و Xbox Series X|S است.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_USER_SCORE_SLUG,
        'title': 'GTA 6 Metacritic user score drops to 5.6 despite 99 Metascore',
        'title_fa': 'امتیاز کاربران GTA 6 در متاکریتیک ۵٫۶ شد؛ متاسکور ۹۹',
        'excerpt_fa': (
            'Gamekult نوشته با باز شدن رأی کاربران در Metacritic، میانگین GTA 6 از بیش از '
            '۱۰ هزار نظر به ۵٫۶ رسید در حالی که متاسکور ۹۹ مانده.'
        ),
        'cover_image': '/blog-media/gta6-metacritic-user-56-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="امتیاز کاربران متاکریتیک GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۶ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.gamekult.com/actualite/gta-6-vs-zelda-ocarina-of-time-la-guerre-absurde-du-review-bombing-eclate-sur-metacritic-3050873236.html" rel="noopener noreferrer" target="_blank">Gamekult</a> جمعه ۶ آذر نوشته میانگین کاربران <strong>GTA 6</strong> در Metacritic بعد از بیش از ۱۰ هزار رأی به ۵٫۶ از ۱۰ افتاده، در حالی که متاسکور منتقدها همچنان ۹۹ از ۱۰۰ است. بخش بزرگی از نمره‌های صفر به حاشیهٔ شخصیت‌ها ربط دارد، نه مشکل فنی.</p>

<p class="blog-story-punch"><strong>افت امتیاز کاربران به‌خاطر خرابی یا باگ تازه نیست. ادیشن و ظرفیت را مشخص کن، بعد قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. خبر متاسکور منتقدها هم در <a href="/blog/خبر-gta-6-امتیاز-99-متاکریتیک">امتیاز ۹۹ متاکریتیک</a> هست.</p>

{_story_frame(
    src='/blog-media/gta6-metacritic-user-56-cover.webp',
    alt='کارت مقایسه متاسکور ۹۹ منتقدها و میانگین ۵٫۶ کاربران برای GTA 6 در Metacritic',
    caption='کارت امتیاز کورمگا برای مقایسهٔ متاسکور ۹۹ و میانگین ۵٫۶ کاربران در ۶ آذر. اسکرین‌شات صفحهٔ Metacritic نیست.',
)}

<h2>چرا میانگین کاربران ۵٫۶ شده</h2>
<p>Gamekult نوشته Metacritic طبق روال همیشگی تا ۳۶ ساعت بعد از انتشار، بخش نظر کاربران را بسته نگه داشت. به‌محض باز شدن صفحه، بیش از ۱۰ هزار رأی ثبت شد و موج صفر دادن میانگین را به ۵٫۶ از ۱۰ کشید پایین.</p>
<p>بخش بزرگی از همین صفرها اصلاً سراغ گرافیک، گیم‌پلی یا طراحی مرحله نمی‌رود. خیلی از نظرها به رابطهٔ جیسون و لوسیا و نقش پررنگ‌تر لوسیا گیر داده‌اند و بعضی‌ها بازی را به «شبیه‌ساز قرار عاشقانه» تشبیه کرده‌اند. از آن طرف متاسکور منتقدها هنوز روی ۹۹ از ۱۰۰ مانده و این حاشیه کیفیت اجرای بازی روی کنسول را عوض نمی‌کنه.</p>

<h2>واکنش طرفدارها علیه Zelda</h2>
<p>بعضی طرفدارهای راکستار که فکر می‌کردند این موج کار طرفدارهای نینتندو است، رفته‌اند سراغ صفحهٔ ریمیک The Legend of Zelda: Ocarina of Time و صفر ثبت کرده‌اند. Gamekult نوشته متاسکور این بازی ۹۵ است و با وجود موج صفرها، به‌خاطر هزاران رأی مثبت قدیمی هنوز روی ۸٫۳ از ۱۰ ایستاده. چند بازی دیگر مثل SoulCalibur هم وسط همین کل‌کل بی‌دلیل صفر گرفته‌اند. خلاصه عدد ۵٫۶ بیشتر نتیجهٔ کل‌کل آنلاین است و مدام تکان می‌خورد.</p>

<p class="blog-story-punch"><strong>چی قطعیه: متاسکور ۹۹ منتقدها، باز شدن رأی کاربران پس از ۳۶ ساعت، و میانگین ۵٫۶ از بیش از ۱۰ هزار رأی در گزارش ۶ آذر Gamekult. چی شایعه است: اینکه افت به ۵٫۶ به‌خاطر خراب بودن نسخهٔ PS5 و Xbox یا عوض شدن نظر منتقدهاست.</strong></p>
</section>

{_faq_html([
    (
        'امتیاز کاربران GTA 6 واقعاً ۵٫۶ شده؟',
        'آره؛ Gamekult در ۶ آذر نوشته بعد از بیش از ۱۰ هزار رأی در Metacritic، میانگین کاربران به ۵٫۶ از ۱۰ رسیده.',
    ),
    (
        'متاسکور منتقدها هم پایین آمده؟',
        'خیر؛ در همان گزارش متاسکور منتقدها همچنان ۹۹ از ۱۰۰ است.',
    ),
    (
        'این افت به‌خاطر باگ و خرابی فنی است؟',
        'خیر؛ Gamekult نوشته بخش بزرگی از صفرها سر رابطهٔ جیسون و لوسیا و کل‌کل آنلاین است، نه مشکل فنی.',
    ),
    (
        'طرفدارهای راکستار به Zelda صفر داده‌اند؟',
        'آره؛ Gamekult نوشته بخشی از طرفدارها به ریمیک Ocarina of Time صفر داده‌اند، ولی میانگین کاربران آن هنوز ۸٫۳ از ۱۰ است.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_PATCH3_SLUG,
        'title': 'GTA 6 third patch unblocks three missions and fixes autosaves',
        'title_fa': 'آپدیت سوم GTA 6 مأموریت‌های گیرکرده را باز کرد',
        'excerpt_fa': (
            'Digital Foundry نوشته آپدیت ۱٫۰۰۳٫۰۰۱ روز ۱۷ آذر سه مأموریت گیرکرده، '
            'اتوسیو و مه گرمایی را درست کرده. محتوای تازه ندارد.'
        ),
        'cover_image': '/blog-media/gta6-patch-dec8-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="آپدیت سوم GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۷ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.digitalfoundry.net/news/2026/12/third-gta-6-patch-fixes-heat-haze-bug-pop-in-autosaves-and-more" rel="noopener noreferrer" target="_blank">Digital Foundry</a> سه‌شنبه ۱۷ آذر نوشته سومین آپدیت بعد از عرضهٔ <strong>GTA 6</strong> با نسخهٔ ۱٫۰۰۳٫۰۰۱ روی PS5 و ۱٫۰٫۳٫۱ روی Xbox Series X|S آمده. نوت راکستار سه مأموریت گیرکرده را باز می‌کند و محتوای تازه ندارد.</p>

<p class="blog-story-punch"><strong>ادیشن و ظرفیت همان استاندارد و آلتیمیت روی کنسول است. اگه داستان گیر کرده، اول بازی را آپدیت کن و قیمت را از جدول همان روز ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>.</p>

{_story_frame(
    src='/blog-media/gta6-patch-dec8-cover.webp',
    alt='کارت آپدیت سوم GTA 6 با نسخه ۱٫۰۰۳ و نام سه مأموریت Fully Catered و Power Play و Cartel Heist',
    caption='کارت کورمگا برای نوت ۱۷ آذر. اسکرین‌شات خود بازی نیست.',
)}

<h2>سه مأموریتی که داستان را نگه می‌داشت</h2>
<p>Fully Catered دو بار در فهرست مأموریت می‌آمد و موقع تمام شدن کرش می‌کرد. Power Play نمی‌شد از آیتم هدف عکس بگیری یا وایت‌بورد را برگردانی. The Cartel Heist بعد از مردن، کیسهٔ انفجاری را از ون حذف می‌کرد و ادامه نمی‌داد.</p>
<p>Digital Foundry نوشته این مدل باگ‌ها را راکستار جلوتر از بقیه درست می‌کند، چون وسط داستان به دیوار خوردن بیشتر از یک ایراد تصویری گزارش می‌شود.</p>

<h2>اتوسیو، مه گرمایی و بقیه</h2>
<p>بقیهٔ فهرست: اتوسیو که درست کار نمی‌کرد، جلوهٔ heat haze، مدل بازیکن که قاطی یا نامرئی می‌شد، گیر کردن داخل Joey's Mod Shop، رد شدن از زمین موقع استفاده از گوشی، Wanted که اشتباه اعمال می‌شد، لینک غلط کاشی فروشگاه، پرش جزئیات اجسام دور، و متن خراب در زبان‌های پشتیبانی‌شده.</p>
<p>حجم را خود نوت راکستار ننوشته. Digital Foundry حدود ۶۰۰ مگابایت روی PS5 و ۱٫۷۷ گیگابایت روی Xbox را آورده و گفته روی PS5 موج‌موج می‌آید و روی Xbox یکجا. محتوای تازه، ادیشن جدید یا تغییر قیمت داخل این فهرست نیست.</p>

<p class="blog-story-punch"><strong>چی قطعیه: نوت ۱۷ آذر راکستار برای نسخهٔ ۱٫۰۰۳٫۰۰۱ و باز شدن سه مأموریت Fully Catered و Power Play و The Cartel Heist. چی شایعه است: محتوای تازه، ادیشن جدید، یا اینکه این آپدیت قیمت اکانت را عوض کرده.</strong></p>
</section>

{_faq_html([
    (
        'آپدیت سوم محتوای تازه دارد؟',
        'خیر؛ نوت راکستار فقط باگ را فهرست کرده و Digital Foundry هم نوشته محتوای تازه ندارد.',
    ),
    (
        'مأموریت Fully Catered درست شده؟',
        'آره؛ دیگر نباید دو بار در فهرست بیاید و موقع تمام شدن کرش کند.',
    ),
    (
        'این آپدیت روی PC هم هست؟',
        'خیر؛ Digital Foundry فقط PS5 و Xbox Series X|S را نوشته.',
    ),
    (
        'قیمت اکانت با این آپدیت عوض شده؟',
        'خیر؛ ادیشن و ظرفیت همان است و قیمت را از جدول همان روز ببین.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_ONLINE_2027_SLUG,
        'title': 'Kotaku sources say GTA 6 online is unlikely before summer 2027',
        'title_fa': 'گزارش Kotaku می‌گوید آنلاین GTA 6 تا تابستان ۲۰۲۷ نیست',
        'excerpt_fa': (
            'GameSpot از منابع Kotaku نوشته آنلاین GTA 6 زودتر از تابستان ۲۰۲۷ نمی‌آید. '
            'راکستار تاریخی اعلام نکرده.'
        ),
        'cover_image': '/blog-media/gta6-online-2027-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="گزارش زمان آنلاین GTA 6">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۹ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.gamespot.com/articles/gta-6-online-might-not-be-here-for-a-while-report-says/" rel="noopener noreferrer" target="_blank">GameSpot</a> پنجشنبه ۱۹ آذر از چند منبع Kotaku نوشته نسخهٔ آنلاین <strong>GTA 6</strong> زودتر از تابستان ۲۰۲۷ نمی‌آید. راکستار هنوز تاریخی برای مولتی‌پلیر نداده.</p>

<p class="blog-story-punch"><strong>تا وقتی آنلاین رسمی نشده، ظرفیت ۲ و ۳ را برای آنلاین بعدی نخر اگر فقط داستان این هفته را می‌خواهی. قیمت کنسول را از جدول همان روز ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. فرق ظرفیت‌ها در <a href="/guides/ps-account-capacities">راهنمای ظرفیت</a> است.</p>

{_story_frame(
    src='/blog-media/gta6-online-2027-cover.webp',
    alt='کارت گزارش تابستان ۲۰۲۷ برای آنلاین GTA 6 با برچسب گزارش نه تاریخ رسمی',
    caption='کارت کورمگا برای گزارش ۱۹ آذر. تاریخ رسمی راکستار نیست.',
)}

<h2>منبع‌ها روی یک روز قفل نیستند</h2>
<p>GameSpot نوشته یک منبع برنامهٔ اولیه را حدود شش ماه بعد از عرضه و شاید اول به‌شکل بتا گفته. منبع‌های دیگر گفته‌اند ممکن است از تابستان ۲۰۲۷ هم دیرتر شود، ولی خیلی از همان منبع‌ها تابستان ۲۰۲۷ را محتمل دانسته‌اند. یکی هم گفته راکستار عجله ندارد، چون خود بازی پر است و GTA Online قبلی هنوز فروش دارد.</p>
<p>همان گزارش می‌گوید صفحهٔ فروش بازی را تک‌نفره توصیف کرده‌اند و راکستار دربارهٔ مولتی‌پلیر حرف نزده. مقایسه با GTA 5 که آنلاینش دو هفته بعد آمد، یا رد دد که بتا یک ماه بعد شروع شد، مال خود GameSpot است و قول راکستار برای GTA 6 نیست.</p>

<p class="blog-story-punch"><strong>چی قطعیه: انتشار این گزارش در ۱۹ آذر و نبودن تاریخ رسمی از راکستار. چی شایعه است: اینکه تابستان ۲۰۲۷ تاریخ قطعی است یا آنلاین جدا از خود بازی فروخته می‌شود.</strong></p>
</section>

{_faq_html([
    (
        'راکستار تابستان ۲۰۲۷ را برای آنلاین اعلام کرده؟',
        'خیر؛ GameSpot نوشته راکستار هنوز دربارهٔ مولتی‌پلیر حرف نزده.',
    ),
    (
        'گزارش می‌گوید زودتر از تابستان ۲۰۲۷ نمی‌آید؟',
        'آره؛ GameSpot از منابع Kotaku این را نوشته، ولی خود منبع‌ها هم روی دقیق بودن تاریخ یکی نیستند.',
    ),
    (
        'راکستار گفته آنلاین جدا فروخته می‌شود؟',
        'خیر؛ این را اعلام نکرده و جدا بودن آنلاین در گزارش حدس است.',
    ),
    (
        'نسخهٔ فعلی تک‌نفره است؟',
        'آره؛ GameSpot نوشته صفحهٔ فروش بازی را تک‌نفره توصیف کرده.',
    ),
])}
""".strip(),
    },
    {
        'slug': GTA6_IRAQ_BAN_SLUG,
        'title': 'Iraq bans GTA 6 sales and fines shops about 20,000 dollars',
        'title_fa': 'عراق GTA 6 را ممنوع کرد؛ جریمه حدود ۲۰ هزار دلار',
        'excerpt_fa': (
            'الجزیره ۱۹ آذر نوشته کمیسیون رسانهٔ عراق فروش GTA 6 را ممنوع کرده '
            'و جریمهٔ مغازه‌ها حدود ۲۰ هزار دلار است.'
        ),
        'cover_image': '/blog-media/gta6-iraq-ban-cover.webp',
        'game_ids': ['ps-gta6'],
        'body_fa': f"""
<section class="blog-story" aria-label="ممنوعیت GTA 6 در عراق">
<p class="blog-story-kicker">خبر · GTA 6 · ۱۹ آذر ۱۴۰۵</p>
<p class="blog-lead"><a href="https://www.aljazeera.com/news/2026/12/10/iraq-bans-grand-theft-auto-vi" rel="noopener noreferrer" target="_blank">الجزیره</a> پنجشنبه ۱۹ آذر از خبرگزاری دولتی عراق نوشته کمیسیون ارتباطات و رسانه فروش <strong>GTA 6</strong> را ممنوع کرده تا جامعه، مخصوصاً بچه‌ها، از محتوای دیجیتال آسیب‌زننده دور بماند.</p>

<p class="blog-story-punch"><strong>این ممنوعیت مال فروش داخل عراق است و جدول اکانت قانونی روی PS5 را عوض نمی‌کند. قیمت همان روز را از جدول ببین.</strong></p>
<p>اگه اکانت قانونی می‌خوای از <a href="/game/ps-gta6">جدول قیمت جی‌تی‌ای ۶</a> شروع کن. مسیر خرید: <a href="/landing/gta6">لندینگ جی‌تی‌ای ۶</a>. ادیشن و ظرفیت همان استاندارد و آلتیمیت است.</p>

{_story_frame(
    src='/blog-media/gta6-iraq-ban-cover.webp',
    alt='کارت ممنوعیت فروش GTA 6 در عراق و جریمه حدود ۲۰ هزار دلار',
    caption='کارت کورمگا برای خبر ۱۹ آذر الجزیره. بیانیهٔ تصویری کمیسیون عراق نیست.',
)}

<h2>جریمه برای فروشنده است</h2>
<p>الجزیره از آنادولو نوشته کسب‌وکاری که بازی را بفروشد یا پخش کند می‌تواند ۳۰ میلیون دینار عراق جریمه شود، یعنی حدود ۲۰ هزار دلار. کمیسیون گفته با راکستار تماس می‌گیرد تا فروش و در دسترس بودن بازی در عراق قطع شود.</p>
<p>دلیل را همان بیانیه خشونت و محتوای جنسی سری GTA نوشته. این حرف رگولاتور عراق است و کیفیت نسخهٔ PS5 یا Xbox را عوض نمی‌کند.</p>

<h2>این ممنوعیت جهانی نیست</h2>
<p>الجزیره از Video Games Chronicle نوشته ژاپن GTA را ممنوع نکرده و برای برهنگی و خشونت سانسورش کرده. نسخهٔ قانونی بازی همچنان روی PS5 و Xbox Series X|S است و این خبر ادیشن تازه‌ای نساخته.</p>

<p class="blog-story-punch"><strong>چی قطعیه: اعلام ممنوعیت فروش در عراق در ۱۹ آذر و جریمهٔ حدود ۲۰ هزار دلار برای فروشنده. چی شایعه است: اینکه بازی در همه‌جا یا در ایران جمع شده، یا راکستار فروش جهانی را متوقف کرده.</strong></p>
</section>

{_faq_html([
    (
        'عراق فروش GTA 6 را ممنوع کرده؟',
        'آره؛ الجزیره ۱۹ آذر از خبرگزاری دولتی عراق این ممنوعیت را نوشته.',
    ),
    (
        'جریمه حدود ۲۰ هزار دلار است؟',
        'آره؛ الجزیره از آنادولو ۳۰ میلیون دینار عراق را حدود ۲۰ هزار دلار نوشته.',
    ),
    (
        'این ممنوعیت فروشگاه‌های ایران را می‌بندد؟',
        'خیر؛ بیانیه مال کمیسیون رسانهٔ عراق است و جدول اکانت PS5 را عوض نمی‌کند.',
    ),
    (
        'راکستار فروش جهانی را قطع کرده؟',
        'خیر؛ الجزیره نوشته کمیسیون عراق می‌خواهد با راکستار تماس بگیرد، نه اینکه راکستار فروش را جهانی متوقف کرده.',
    ),
])}
""".strip(),
    },

]


def is_original_source_url(url: str | None) -> bool:
    return bool(url) and str(url).startswith(ORIGINAL_SOURCE_PREFIX)


def _rename_seo_slugs(*, emit) -> None:
    pillar_slugs = {item['slug'] for item in SEO_PILLAR_POSTS}
    for old_slug, new_slug in SEO_SLUG_RENAMES:
        old_source = f'{ORIGINAL_SOURCE_PREFIX}{old_slug}'
        new_source = f'{ORIGINAL_SOURCE_PREFIX}{new_slug}'
        old = BlogPost.objects.filter(source_url=old_source).first()
        if not old:
            old = BlogPost.objects.filter(slug=old_slug).first()
        if not old:
            continue
        if BlogPost.objects.filter(source_url=new_source).exclude(pk=old.pk).exists():
            continue
        if BlogPost.objects.filter(slug=new_slug).exclude(pk=old.pk).exists():
            continue
        old.slug = new_slug
        old.source_url = new_source
        fields = ['slug', 'source_url', 'updated_at']
        # Adopt crawled/admin-edited news into the pillar so hub links and
        # indexable slugs stay in code, not frozen on the hashed URL.
        if new_slug in pillar_slugs and old.admin_edited:
            old.admin_edited = False
            fields.append('admin_edited')
        old.save(update_fields=fields)
        emit(f'  seo blog: renamed {old_slug} -> {new_slug}')


def ensure_seo_blog_posts(*, log=None) -> dict[str, int]:
    """Upsert and publish original SEO pillar posts (kept separate from crawl news)."""
    emit = log or (lambda _msg: None)
    created = 0
    updated = 0
    unpublished = 0
    now = timezone.now()
    _rename_seo_slugs(emit=emit)

    for item_index, item in enumerate(SEO_PILLAR_POSTS):
        source_url = f'{ORIGINAL_SOURCE_PREFIX}{item["slug"]}'
        # A crawler may have published this slug before it became a curated
        # Coremega story. Adopt that row so the public URL remains unchanged.
        existing_source = BlogPost.objects.filter(source_url=source_url).first()
        if existing_source is not None and existing_source.admin_edited:
            if not existing_source.is_indexable or not existing_source.is_published:
                existing_source.is_indexable = True
                existing_source.is_published = True
                existing_source.save(
                    update_fields=['is_indexable', 'is_published', 'updated_at']
                )
                emit(f'  seo blog: indexable admin-edited {item["slug"]}')
            else:
                emit(f'  seo blog: skipped admin-edited {item["slug"]}')
            continue
        if existing_source is None:
            crawled = BlogPost.objects.filter(slug=item['slug']).first()
            if crawled is not None:
                if crawled.admin_edited:
                    if not crawled.is_indexable or not crawled.is_published:
                        crawled.is_indexable = True
                        crawled.is_published = True
                        crawled.save(
                            update_fields=['is_indexable', 'is_published', 'updated_at']
                        )
                        emit(f'  seo blog: indexable admin-edited {item["slug"]}')
                    else:
                        emit(f'  seo blog: skipped admin-edited {item["slug"]}')
                    continue
                crawled.source_url = source_url
                crawled.save(update_fields=['source_url', 'updated_at'])
        defaults = {
            'slug': item['slug'],
            'title': item.get('title') or '',
            'title_fa': item['title_fa'],
            'excerpt_fa': item.get('excerpt_fa') or '',
            'body_fa': item.get('body_fa') or '',
            'cover_image': item.get('cover_image') or '',
            'is_published': True,
            'is_indexable': True,
            'related_game_id': (item.get('game_ids') or [''])[0] or '',
            'trusted_site': None,
        }
        obj, was_created = BlogPost.objects.update_or_create(
            source_url=source_url,
            defaults=defaults,
        )
        # Keep published_at stable on updates; set on create / if missing.
        if was_created or not obj.published_at:
            # Preserve list order when several new stories are seeded together:
            # the last story becomes the newest homepage card.
            obj.published_at = now + timedelta(microseconds=item_index)
            obj.save(update_fields=['published_at', 'updated_at'])
        if was_created:
            created += 1
            emit(f'  seo blog: created {item["slug"]}')
        else:
            updated += 1
            emit(f'  seo blog: updated {item["slug"]}')

    for slug in SEO_UNPUBLISH_SLUGS:
        source_url = f'{ORIGINAL_SOURCE_PREFIX}{slug}'
        n = BlogPost.objects.filter(
            source_url=source_url, is_published=True, admin_edited=False
        ).update(is_published=False)
        if n:
            unpublished += n
            emit(f'  seo blog: unpublished {slug}')

    for old_slug, new_slug in SEO_SLUG_RENAMES:
        leftover = BlogPost.objects.filter(slug=old_slug).exclude(slug=new_slug)
        n = leftover.filter(is_published=True).update(is_published=False)
        if n:
            unpublished += n
            emit(f'  seo blog: unpublished leftover {old_slug}')

    return {
        'created': created,
        'updated': updated,
        'unpublished': unpublished,
        'total': len(SEO_PILLAR_POSTS),
    }
