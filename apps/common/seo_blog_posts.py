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

# Transactional keywords around legal-account intent + hot games + guide links.
SEO_PILLAR_POSTS: list[dict] = [
    {
        'slug': 'gheymat-account-gta-6',
        'title': 'GTA 6 legal account campaign guide',
        'title_fa': 'GTA 6؛ از تاریخ انتشار تا قیمت اکانت قانونی',
        'excerpt_fa': (
            'GTA 6 روز ۱۹ نوامبر ۲۰۲۶ منتشر می‌شه. اینجا آخرین خبرهای رسمی، '
            'نسخه‌های بازی و نکاتی که قبل از خرید اکانت قانونی باید بدونی رو می‌خونی.'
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

<h2>کدوم ظرفیت به درد تو می‌خوره؟</h2>
<ul>
<li><strong>ظرفیت ۱:</strong> فقط آفلاین؛ مناسب کسی که بیشتر برای داستان بازی می‌آد.</li>
<li><strong>ظرفیت ۲:</strong> آنلاین و آفلاین؛ انتخاب کامل‌تر برای کسی که هر دو بخش رو می‌خواد.</li>
<li><strong>ظرفیت ۳:</strong> فقط آنلاین؛ معمولاً اقتصادی‌تره، ولی بدون اینترنت انتخاب مطمئنی نیست.</li>
</ul>
<p>اگه هنوز بین این سه مورد شک داری، <a href="/guides/ps-account-capacities">راهنمای کامل ظرفیت‌ها</a> رو بخون.</p>

<h2>قبل از خرید این چند مورد رو چک کن</h2>
<ol>
<li>اسم ادیشن دقیقاً همونی باشه که می‌خوای.</li>
<li>ظرفیت داخل عنوان و توضیحات آفر مشخص باشه.</li>
<li>موجودی و شرایط فعال‌سازی فروشگاه رو بخون.</li>
<li>قیمت چند فروشگاه رو با هم ببین؛ ارزون‌ترین گزینه همیشه بهترین انتخاب نیست.</li>
<li>اگه توضیحات آفر مبهمه، قبل از پرداخت از فروشگاه سؤال کن.</li>
</ol>

<h2>تا انتشار چه خبرهایی رو دنبال کنیم؟</h2>
<p>تریلر بعدی، نمایش گیم‌پلی، جزئیات GTA Online و قیمت رسمی ادیشن‌ها مهم‌ترین خبرهای ماه‌های آینده‌ان. این مطلب با خبرهای رسمی به‌روز می‌شه؛ نه با هر شایعه‌ای که در شبکه‌های اجتماعی می‌چرخه.</p>

<h2>خلاصهٔ ماجرا</h2>
<p>GTA 6 در <strong>۱۹ نوامبر ۲۰۲۶</strong> برای PS5 و Xbox Series X|S می‌آد. برای خرید عجله نکن؛ اول ادیشن و ظرفیت مناسب خودت رو انتخاب کن، بعد <a href="/game/ps-gta6">قیمت فروشگاه‌ها رو کنار هم ببین</a>.</p>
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
        'body_fa': """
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
<p>جمع‌بندی: شفافیت مسیر &gt; ارزان‌ترین عدد مبهم. شروع سریع: <a href="/games">مقایسه قیمت اکانت قانونی</a>.</p>
""".strip(),
    },
    {
        'slug': 'gheymat-account-fc-27',
        'title': 'EA Sports FC 27 legal account price guide',
        'title_fa': 'قیمت اکانت قانونی FC 27 — قبل از خرید چه ظرفیتی بگیریم؟',
        'excerpt_fa': (
            'اگر دنبال قیمت اکانت FC 27 هستید، اول ظرفیت مناسب را انتخاب کنید، '
            'بعد قیمت فروشگاه‌ها را در Coremega مقایسه کنید.'
        ),
        'cover_image': (
            'https://cdn.cloudflare.steamstatic.com/steam/apps/4080220/library_600x900.jpg'
        ),
        'game_ids': ['ps-ea-fc-27'],
        'body_fa': """
<p class="blog-lead">برای خیلی‌ها اولین سرچ بعد از انتشار فصل جدید فوتبال، «قیمت اکانت FC 27» است. ارزان‌ترین عدد همیشه بهترین خرید نیست — اول باید بدانید <strong>کدام ظرفیت</strong> با سبک بازی‌تان جور است.</p>
<h2>ظرفیت مناسب برای FC 27</h2>
<p>در اکانت قانونی پلی‌استیشن معمولاً سه ظرفیت می‌بینید:</p>
<ul>
<li><strong>ظرفیت ۱</strong> فقط آفلاین</li>
<li><strong>ظرفیت ۲</strong> آنلاین و آفلاین — پیشنهاد بیشتر گیمرها برای Ultimate Team و آنلاین</li>
<li><strong>ظرفیت ۳</strong> فقط آنلاین — اغلب اقتصادی‌تر اگر اینترنت پایدار دارید</li>
</ul>
<p>جزئیات کامل را در <a href="/guides/ps-account-capacities">راهنمای ظرفیت ۱، ۲ و ۳</a> بخوانید.</p>
<h2>چطور قیمت را درست مقایسه کنیم</h2>
<p>Coremega فروشگاه نیست؛ قیمت و موجودی فروشگاه‌های واقعی را کنار هم می‌چیند. در صفحهٔ <a href="/game/ps-ea-fc-27">قیمت اکانت FC 27</a> ظرفیت را فیلتر کنید، جدول فروشگاه‌ها را ببینید و با «مشاهده در فروشگاه» خرید را آنجا تکمیل کنید.</p>
<p>قبل از پرداخت در فروشگاه، نوع ظرفیت و شرایط همان فروشگاه را دوباره چک کنید. دربارهٔ مسیر شفاف خرید در <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a> بیشتر بخوانید.</p>
<h2>جمع‌بندی</h2>
<p>۱) ظرفیت را با نیازتان هماهنگ کنید · ۲) قیمت را در کاتالوگ مقایسه کنید · ۳) در فروشگاه بخرید. مسیر سریع: <a href="/game/ps-ea-fc-27">مقایسه قیمت FC 27</a>.</p>
""".strip(),
    },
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
        'body_fa': """
<p class="blog-lead"><strong>Borderlands 4</strong> از همان بازی‌هایی است که هم تک‌نفره و هم کوآپ آنلاین طرفدار دارد. برای همین موقع خرید اکانت قانونی، انتخاب ظرفیت مهم‌تر از چند هزار تومان اختلاف قیمت است.</p>
<h2>اکانت قانونی یعنی چه؟</h2>
<p>یعنی مسیر خرید شفاف از فروشگاه واقعی، با نوع ظرفیت مشخص — نه وعدهٔ مبهم. خلاصهٔ موضوع در <a href="/guides/legal-ps-accounts">اکانت قانونی</a>.</p>
<h2>ظرفیت را با سبک لوترشوتینگ هماهنگ کنید</h2>
<p>اگر با دوست آنلاین بازی می‌کنید، معمولاً ظرفیت ۲ یا ۳ منطقی‌تر است. اگر بیشتر آفلاین و داستان می‌روید، جزئیات هر آفر را در جدول قیمت ببینید. راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>مقایسه قیمت در Coremega</h2>
<p>در صفحهٔ <a href="/game/ps-borderlands4">قیمت اکانت Borderlands 4</a> فروشگاه‌ها را یک‌جا ببینید. رتبهٔ قیمت دستکاری نمی‌شود؛ خرید در سایت همان فروشگاه انجام می‌شود.</p>
<p>بعد از انتخاب ظرفیت، لینک «مشاهده در فروشگاه» را بزنید و قبل از پرداخت، موجودی و شرایط را دوباره بررسی کنید.</p>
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
        'body_fa': """
<p class="blog-lead">برای خیلی‌ها سرچ «<strong>خرید اکانت قانونی اسپایدرمن ۲</strong>» یعنی پیدا کردن مسیر شفاف قبل از پرداخت. ارزان‌ترین عدد اگر ظرفیت نامشخص باشد، خرید خوبی نیست.</p>
<h2>اول اکانت قانونی، بعد قیمت</h2>
<p>اکانت قانونی یعنی فروشگاه واقعی و ظرفیت مشخص. اگر تازه واردید، <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a> را بخوانید.</p>
<h2>ظرفیت مناسب برای اسپایدرمن ۲</h2>
<p>بیشتر گیمرها برای تجربه انعطاف‌پذیر سراغ ظرفیت ۲ می‌روند؛ اگر فقط آنلاین می‌خواهید، ظرفیت ۳ را هم در جدول ببینید. راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>مقایسه قیمت الان</h2>
<p>در صفحهٔ <a href="/game/ps-spiderman2">قیمت اکانت Spider-Man 2</a> فروشگاه‌ها را فیلتر و مقایسه کنید. Coremega فروشنده نیست؛ با «مشاهده در فروشگاه» خرید را آنجا تمام کنید.</p>
<p>چک‌لیست عمومی قبل از پرداخت: <a href="/blog/checklist-kharid-account-ghanooni">چک‌لیست خرید اکانت قانونی</a>.</p>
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
        'body_fa': """
<p class="blog-lead">شوترهای DOOM معمولاً هم کمپین قوی دارند هم لحظه‌های آنلاین. اگر دنبال <strong>قیمت اکانت DOOM: The Dark Ages</strong> هستید، اول مشخص کنید بیشتر آفلاین می‌روید یا همیشه آنلاینید.</p>
<h2>سه ظرفیت، سه تجربه</h2>
<p><strong>ظرفیت ۱</strong> برای تجربه آفلاین · <strong>ظرفیت ۲</strong> برای انعطاف آنلاین/آفلاین · <strong>ظرفیت ۳</strong> برای آنلاین اقتصادی. توضیح کامل: <a href="/guides/ps-account-capacities">راهنمای ظرفیت‌ها</a>.</p>
<h2>مقایسه قیمت الان</h2>
<p>جدول به‌روز فروشگاه‌ها را در <a href="/game/ps-doom-dark-ages">صفحه قیمت اکانت DOOM: The Dark Ages</a> ببینید. Coremega فروشنده نیست؛ لایهٔ تصمیم قبل از خرید است.</p>
<p>اگر تازه با مفهوم اکانت قانونی آشنا شده‌اید، <a href="/guides/legal-ps-accounts">این راهنما</a> را بخوانید، بعد به <a href="/games">کاتالوگ بازی‌ها</a> برگردید.</p>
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
