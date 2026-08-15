"""Original SEO pillar posts (not crawled). Upserted by management command / crawl tick."""

from __future__ import annotations

from django.utils import timezone

from apps.common.models import BlogPost

ORIGINAL_SOURCE_PREFIX = 'https://coremega.ir/original/'

# Merged into gheymat-account-gta-6; keep URL redirects on the front, unpublish here.
SEO_UNPUBLISH_SLUGS: tuple[str, ...] = (
    'kharid-account-gta-6',
    'gta-6-zarfiat-account',
    'gta-6-zaman-enteshar',
)

# Campaign hub article — published for direct/banner links, hidden from /blog guides grid.
SEO_CAMPAIGN_SLUGS: frozenset[str] = frozenset({'gheymat-account-gta-6'})

# Hot-money SEO order (matches product priority; used by front guide tiles too).
SEO_GUIDE_PRIORITY_SLUGS: tuple[str, ...] = (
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
<p class="blog-lead">بعد از سال‌ها شایعه، لیک و چند بار جابه‌جایی تاریخ، بالاخره می‌دونیم چه روزی باید منتظر <strong>GTA 6</strong> باشیم. اگه می‌خوای بدونی بازی کی می‌آد، داستانش دربارهٔ چیه و موقع خرید اکانت باید حواست به چی باشه، همه‌چیز همین‌جاست.</p>

<h2>فعلاً چه چیزهایی قطعی شده؟</h2>
<ul>
<li><strong>تاریخ انتشار:</strong> ۱۹ نوامبر ۲۰۲۶؛ یعنی حدود ۲۸ آبان ۱۴۰۵.</li>
<li><strong>کنسول‌ها:</strong> پلی‌استیشن ۵ و Xbox Series X|S.</li>
<li><strong>شخصیت‌های اصلی:</strong> لوسیا و جیسون.</li>
<li><strong>نقشه:</strong> ایالت لئونیدا و نسخه‌ای بزرگ‌تر و زنده‌تر از Vice City.</li>
</ul>
<p>راک‌استار این تاریخ رو در <a href="https://www.rockstargames.com/VI" rel="noopener noreferrer" target="_blank">صفحهٔ رسمی GTA VI</a> نوشته و Take-Two هم در گزارش‌های ۲۰۲۶ دوباره تأییدش کرده. پس فعلاً ۱۹ نوامبر معتبرترین تاریخی‌ـه که داریم.</p>

<h2>از تریلرها چی فهمیدیم؟</h2>
<p>این بار قصه حول لوسیا و جیسون می‌چرخه؛ دو نفری که بعد از خراب‌شدن یک سرقت، وسط یک ماجرای جنایی بزرگ گیر می‌افتن. فضای آفتابی Vice City هنوز سر جاشه، ولی پشت این ظاهر رنگی با دنیایی پر از جرم، شبکه‌های اجتماعی و آدم‌های عجیب طرفیم.</p>
<p>تریلر دوم بخش بیشتری از رابطهٔ لوسیا و جیسون، شهرها، ساحل‌ها و حیات‌وحش لئونیدا رو نشون داد. هنوز گیم‌پلی کامل و بدون تدوین ندیدیم؛ بنابراین ویدیوهایی که با عنوان «گیم‌پلی نهایی» می‌چرخن، لزوماً رسمی نیستن.</p>

<h2>نسخه استاندارد یا آلتیمیت؟</h2>
<p>موقع خرید فقط اسم GTA 6 رو نبین. نسخهٔ استاندارد و <strong>Ultimate Edition</strong> محتویات و قیمت یکسانی ندارن. بعضی بسته‌های پیش‌خرید هم آیتم‌های اضافه می‌دن؛ پس قبل از پرداخت، اسم ادیشن داخل آفر فروشگاه رو با نسخه‌ای که واقعاً می‌خوای چک کن.</p>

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
<p>تریلر بعدی، نمایش گیم‌پلی، جزئیات GTA Online و قیمت رسمی ادیشن‌ها مهم‌ترین خبرهای ماه‌های آینده‌ان. این مطلب با خبرهای رسمی به‌روز می‌شه؛ نه با هر شایعه‌ای که در شبکه‌های اجتماعی می‌چرخه. نزدیک لانچ دوباره <a href="/game/ps-gta6">جدول قیمت</a> رو چک کن.</p>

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
<div class="blog-faq-a"><p>محتوا و قیمت یکسان نیست. قبل از پرداخت اسم ادیشن داخل آفر را با نسخه‌ای که می‌خوای مطابقت بده.</p></div>
</details>
</section>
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
<p class="blog-lead">سرچ «<strong>فیفا ۲۷</strong>»، «<strong>FC 27</strong>» یا «<strong>FIFA 27</strong>» معمولاً یعنی فصل جدید فوتبال آمده و می‌خوای بدون سردرگمی بخری. فیفا و FC 27 یکی هستند — ارزان‌ترین عدد اگر ظرفیت یا ادیشن اشتباه باشد، خرید بدی است. اول سبک بازی‌ات را مشخص کن. نقطهٔ شروع: <a href="/guides/fc-27">راهنمای فیفا ۲۷</a>.</p>

<h2>اکانت قانونی یعنی چه؟</h2>
<p>یعنی فروشگاه واقعی، ظرفیت مشخص و خرید در همان صفحهٔ محصول فروشگاه — نه وعدهٔ مبهم در چت. توضیح کامل: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>

<h2>FC 27 بیشتر آنلاین است یا آفلاین؟</h2>
<p>EA Sports FC هم کمپین/کیک‌آف دارد هم <strong>Ultimate Team</strong> و آنلاین رقابتی. اگر UT، Division Rivals یا کوآپ آنلاین بازی می‌کنی، اکانت باید برای آنلاین مناسب باشد. اگر فقط گهگاه آفلاین با دوست محلی بازی می‌کنی، ظرفیت ارزان‌تر گاهی کافی است — ولی برای فصل فوتبال معمولاً آنلاین مهم است.</p>

<h2>ادیشن‌ها را قاطی نکن</h2>
<p>استاندارد، Ultimate و بسته‌های خاص محتویات و قیمت یکسانی ندارند. بعضی ادیشن‌ها امتیاز UT، آیتم پیش‌سفارش یا دسترسی زودتر می‌دهند. قبل از پرداخت، <strong>اسم دقیق ادیشن</strong> داخل عنوان آفر فروشگاه را بخوان؛ «FC 27» به‌تنهایی کافی نیست.</p>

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
        'اگر محتوای اضافه و امتیاز UT برایت مهم است Ultimate را چک کن؛ وگرنه استاندارد معمولاً کافی است — اسم ادیشن آفر را بخوان.',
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
        'title_fa': 'خرید اکانت قانونی Battlefield 6 — آنلاین، ظرفیت و قیمت',
        'excerpt_fa': (
            'Battlefield 6 عمدتاً تجربهٔ آنلاین بزرگ‌مقیاس است. قبل از خرید اکانت قانونی، '
            'ظرفیت مناسب را انتخاب کن و قیمت فروشگاه‌ها را در Coremega مقایسه کن.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-battlefield-6-v2.jpg',
        'game_ids': ['ps-battlefield-6'],
        'body_fa': f"""
<p class="blog-lead">سرچ «<strong>قیمت اکانت Battlefield 6</strong>» معمولاً یعنی می‌خواهی وارد نقشه‌های شلوغ و اسکاد شووی. اینجا بازی بیشتر از یک شوتر کمپین‌محور، حول <strong>آنلاین</strong> می‌چرخد — پس ظرفیت اشتباه یعنی پول هدررفته.</p>

<h2>اکانت قانونی چیست؟</h2>
<p>فروشگاه واقعی + ظرفیت شفاف + خرید در همان سایت فروشگاه. جزئیات: <a href="/guides/legal-ps-accounts">اکانت قانونی</a>.</p>

<h2>آنلاین بودن بازی را جدی بگیر</h2>
<p>Battlefield برای اکثر بازیکن‌ها یعنی حالت‌های چندنفره، اسکاد و نقشهٔ وسیع. اگر اینترنت ناپایدار داری یا فقط آفلاین می‌خواهی، قبل از خرید دوباره فکر کن. برای تجربهٔ اصلی بازی، ظرفیت آنلاین‌دار منطقی‌تر است.</p>

<h2>ادیشن‌ها</h2>
<p>نسخهٔ استاندارد و ادیشن‌های بالاتر ممکن است اسکین، بوست یا محتوای اضافه داشته باشند. اسم دقیق ادیشن داخل آفر را بخوان؛ «Battlefield 6» به‌تنهایی کافی نیست.</p>

<h2>کدام ظرفیت؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> فقط آفلاین — برای این فرنچایز معمولاً انتخاب ضعیفی است.</li>
<li><strong>ظرفیت ۲:</strong> آنلاین/آفلاین — امن‌ترین انتخاب عمومی.</li>
<li><strong>ظرفیت ۳:</strong> فقط آنلاین — اگر مطمئنی همیشه آنلاین بازی می‌کنی.</li>
</ul>
<p><a href="/guides/ps-account-capacities">راهنمای ظرفیت‌ها</a></p>

<h2>مقایسه قیمت</h2>
<p>نزدیک لانچ سیزن یا تخفیف بزرگ، موجودی و قیمت سریع عوض می‌شود. همان روز مقایسه کن.</p>
{_cta('ps-battlefield-6', 'مقایسه قیمت اکانت Battlefield 6')}

<h2>اشتباهات رایج</h2>
<ul>
<li>خرید ظرفیت ۱ برای بازی عمدتاً آنلاین</li>
<li>قاطی کردن با Battlefield قدیمی‌تر</li>
<li>نادیده گرفتن شرایط فروشگاه قبل از پرداخت</li>
</ul>

<h2>چک‌لیست قبل از پرداخت</h2>
<ol>
<li>عنوان دقیقاً Battlefield 6 باشد.</li>
<li>ظرفیت آنلاین‌دار با نیازت جور باشد.</li>
<li>ادیشن مشخص باشد.</li>
<li>چند فروشگاه را مقایسه کن.</li>
</ol>

{_faq_html([
    (
        'بدون اینترنت می‌توان Battlefield 6 بازی کرد؟',
        'تجربهٔ اصلی آنلاین است. اگر اینترنت نداری، قبل از خرید مطمئن شو آفر و ظرفیت با نیازت می‌خواند.',
    ),
    (
        'ظرفیت ۳ برای اسکاد کافی است؟',
        'اگر فقط آنلاین می‌روی و اینترنت پایدار داری، معمولاً بله. برای انعطاف بیشتر ظرفیت ۲ را ببین.',
    ),
    (
        'Coremega فروشنده است؟',
        'خیر؛ مقایسه‌گر قیمت است و خرید در فروشگاه انجام می‌شود.',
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
<p class="blog-lead">سرچ «<strong>قیمت اکانت Resident Evil Requiem</strong>» معمولاً یعنی می‌خواهی وارد یک تجربهٔ وحشت تک‌نفره شوی — ولی باز هم ادیشن اشتباه یا ظرفیت نامشخص خرید را خراب می‌کند.</p>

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
<p>ادیشن بالاتر معمولاً پس فصل، آیتم یا محتوای اضافه دارد. اختلاف قیمت را با چیزی که واقعاً استفاده می‌کنی بسنج. عنوان آفر باید <strong>Shadows</strong> باشد نه Valhalla/Odyssey.</p>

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
<p>اگر Kombat League، کشتی با دوست آنلاین یا محتوای فصلی می‌خواهی، ظرفیت آنلاین‌دار بگیر. اگر فقط استوری و تاور آفلاین می‌روی، ظرفیت ۱ ممکن است کافی باشد. Definitive Edition را با نسخهٔ پایه اشتباه نگیر — اگر آفر «Definitive» است، همان را می‌گیری.</p>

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
        'خیر؛ مقایسه‌گر قیمت است.',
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
]


def is_original_source_url(url: str | None) -> bool:
    return bool(url) and str(url).startswith(ORIGINAL_SOURCE_PREFIX)


def ensure_seo_blog_posts(*, log=None) -> dict[str, int]:
    """Upsert and publish original SEO pillar posts (kept separate from crawl news)."""
    emit = log or (lambda _msg: None)
    created = 0
    updated = 0
    unpublished = 0
    now = timezone.now()

    for item in SEO_PILLAR_POSTS:
        source_url = f'{ORIGINAL_SOURCE_PREFIX}{item["slug"]}'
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
            obj.published_at = now
            obj.save(update_fields=['published_at', 'updated_at'])
        if was_created:
            created += 1
            emit(f'  seo blog: created {item["slug"]}')
        else:
            updated += 1
            emit(f'  seo blog: updated {item["slug"]}')

    for slug in SEO_UNPUBLISH_SLUGS:
        source_url = f'{ORIGINAL_SOURCE_PREFIX}{slug}'
        n = BlogPost.objects.filter(source_url=source_url, is_published=True).update(
            is_published=False
        )
        if n:
            unpublished += n
            emit(f'  seo blog: unpublished {slug}')

    return {
        'created': created,
        'updated': updated,
        'unpublished': unpublished,
        'total': len(SEO_PILLAR_POSTS),
    }
