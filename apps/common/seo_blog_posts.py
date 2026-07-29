"""Original SEO pillar posts (not crawled). Upserted by management command / crawl tick."""

from __future__ import annotations

from django.utils import timezone

from apps.common.models import BlogPost

ORIGINAL_SOURCE_PREFIX = 'https://coremega.ir/original/'

# Transactional keywords around legal-account intent + hot games + guide links.
SEO_PILLAR_POSTS: list[dict] = [
    {
        'slug': 'gheymat-account-gta-6',
        'title': 'GTA 6 legal account price guide',
        'title_fa': 'قیمت اکانت قانونی GTA 6 (جی‌تی‌ای ۶) — قبل از انتشار چه رصد کنیم؟',
        'excerpt_fa': (
            'برای سرچ قیمت اکانت قانونی GTA 6 / GTA VI / جی‌تی‌ای ۶: صفحه مقایسه '
            'Coremega را بوکمارک کنید و نزدیک انتشار ظرفیت و فروشگاه را چک کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-gta6.png',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<p class="blog-lead">سرچ «<strong>قیمت اکانت قانونی GTA 6</strong>» یا «قیمت جی‌تی‌ای ۶» نزدیک انتشار آبان‌محور خیلی داغ می‌شود. از الان مسیر شفاف را بشناسید تا وقتی آفرها آمد، عجله باعث خرید مبهم نشود.</p>
<h2>GTA 6، GTA VI و جی‌تی‌ای ۶</h2>
<p>هر سه یک بازی‌اند: <strong>Grand Theft Auto VI</strong>. صفحهٔ ستون: <a href="/guides/gta-6">راهنمای جی‌تی‌ای ۶</a>.</p>
<h2>کجا قیمت را ببینیم؟</h2>
<p>Coremega فروشنده نیست. در <a href="/game/ps-gta6">صفحه قیمت اکانت Grand Theft Auto VI</a> فروشگاه‌های همگام‌شده را مقایسه کنید؛ با «مشاهده در فروشگاه» خرید را آنجا تمام کنید.</p>
<h2>قبل از فعال شدن آفرها چه کار کنیم؟</h2>
<ul>
<li>صفحه قیمت را ذخیره کنید</li>
<li>ظرفیت ۱/۲/۳ را از <a href="/guides/ps-account-capacities">راهنمای ظرفیت</a> یاد بگیرید</li>
<li>مفهوم <a href="/guides/legal-ps-accounts">اکانت قانونی</a> را مرور کنید</li>
</ul>
<p>چک‌لیست عمومی: <a href="/blog/checklist-kharid-account-ghanooni">قبل از پرداخت</a>.</p>
""".strip(),
    },
    {
        'slug': 'kharid-account-gta-6',
        'title': 'Buy GTA 6 legal account guide',
        'title_fa': 'خرید اکانت قانونی جی‌تی‌ای ۶ (GTA VI) — مسیر شفاف تا فروشگاه',
        'excerpt_fa': (
            'راهنمای خرید اکانت قانونی GTA 6: اول ظرفیت و فروشگاه شفاف، بعد مقایسه قیمت '
            'در Coremega و تکمیل خرید در سایت فروشگاه.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-gta6.png',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<p class="blog-lead">اگر هدف‌تان <strong>خرید اکانت قانونی جی‌تی‌ای ۶</strong> است، ترتیب مهم است: شفافیت مسیر &gt; ارزان‌ترین عدد مبهم.</p>
<h2>گام ۱ — اکانت قانونی</h2>
<p>فروشگاه واقعی + ظرفیت مشخص. خلاصه: <a href="/guides/legal-ps-accounts">اکانت قانونی چیست؟</a></p>
<h2>گام ۲ — ظرفیت</h2>
<p>برای تجربه منعطف معمولاً ظرفیت ۲ مطرح است؛ اگر فقط آنلاین می‌خواهید ظرفیت ۳ را هم ببینید. <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a> · مطلب اختصاصی: <a href="/blog/gta-6-zarfiat-account">GTA VI و ظرفیت</a>.</p>
<h2>گام ۳ — مقایسه و خرید</h2>
<p>در <a href="/game/ps-gta6">قیمت اکانت GTA 6</a> جدول را ببینید، بعد در فروشگاه پرداخت کنید. جزئیات خوشه: <a href="/guides/gta-6">جی‌تی‌ای ۶ / GTA 6 / GTA VI</a>.</p>
""".strip(),
    },
    {
        'slug': 'gta-6-zarfiat-account',
        'title': 'GTA VI account capacity guide',
        'title_fa': 'GTA VI و ظرفیت ۱/۲/۳ — برای جی‌تی‌ای ۶ کدام را بگیریم؟',
        'excerpt_fa': (
            'قبل از خرید اکانت قانونی GTA 6، ظرفیت آفلاین/آنلاین را با سبک بازی‌تان '
            'هماهنگ کنید؛ بعد قیمت فروشگاه‌ها را مقایسه کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-gta6.png',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<p class="blog-lead">برای <strong>GTA VI</strong> اختلاف قیمت بدون فهم ظرفیت، تصمیم را خراب می‌کند.</p>
<h2>سه ظرفیت به زبان ساده</h2>
<p><strong>۱</strong> فقط آفلاین · <strong>۲</strong> آنلاین و آفلاین · <strong>۳</strong> فقط آنلاین. شرح کامل: <a href="/guides/ps-account-capacities">راهنمای ظرفیت‌ها</a>.</p>
<h2>پیشنهاد عملی نزدیک انتشار</h2>
<p>اگر آنلاین و استوری برایتان مهم است، اول آفرهای ظرفیت ۲ را در <a href="/game/ps-gta6">صفحه قیمت جی‌تی‌ای ۶</a> ببینید؛ بعد با بودجه ظرفیت ۳ را هم مقایسه کنید.</p>
<p>هاب موضوعی: <a href="/guides/gta-6">راهنمای GTA 6</a> · خرید: <a href="/blog/kharid-account-gta-6">مسیر خرید اکانت قانونی</a>.</p>
""".strip(),
    },
    {
        'slug': 'gta-6-zaman-enteshar',
        'title': 'GTA 6 release window Aban 1405',
        'title_fa': 'GTA 6 کی می‌آید؟ بازهٔ پاییز ۲۰۲۶ و آبان برای جی‌تی‌ای ۶',
        'excerpt_fa': (
            'زمان انتشار مورد انتظار Grand Theft Auto VI / GTA 6 / جی‌تی‌ای ۶ طبق اعلام '
            'Rockstar: پاییز ۲۰۲۶ — نزدیک آبان ۱۴۰۵. از الان صفحه قیمت را آماده کنید.'
        ),
        'cover_image': 'https://coremega.ir/covers/ps-gta6.png',
        'game_ids': ['ps-gta6'],
        'body_fa': """
<p class="blog-lead">سوال پرتکرار: <strong>GTA 6 کی منتشر می‌شود؟</strong> طبق اعلام رسمی Rockstar، پنجرهٔ هدف <strong>پاییز ۲۰۲۶</strong> است که در تقویم شمسی معمولاً با <strong>آبان ۱۴۰۵</strong> هم‌پوشانی دارد. روز و ساعت دقیق را از منبع رسمی چک کنید.</p>
<h2>چرا از الان صفحه قیمت مهم است؟</h2>
<p>نزدیک لانچ، سرچ «قیمت اکانت قانونی GTA 6» و «خرید اکانت جی‌تی‌ای ۶» اوج می‌گیرد. صفحهٔ <a href="/game/ps-gta6">مقایسه قیمت</a> و هاب <a href="/guides/gta-6">جی‌تی‌ای ۶</a> را از قبل بوکمارک کنید.</p>
<h2>Coremega چه کمکی می‌کند؟</h2>
<p>وقتی آفرها بیاید، ظرفیت و قیمت فروشگاه‌ها را یک‌جا می‌بینید — بدون اینکه خودمان فروشنده باشیم. مسیر خرید: <a href="/blog/kharid-account-gta-6">خرید اکانت قانونی GTA VI</a>.</p>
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

    return {
        'created': created,
        'updated': updated,
        'unpublished': 0,
        'total': len(SEO_PILLAR_POSTS),
    }
