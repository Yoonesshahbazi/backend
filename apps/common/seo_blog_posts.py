"""Original SEO pillar posts (not crawled). Upserted by management command / crawl tick."""

from __future__ import annotations

from django.utils import timezone

from apps.common.models import BlogPost

ORIGINAL_SOURCE_PREFIX = 'https://coremega.ir/original/'

# First Wave-4 batch: transactional keywords around hot featured games + guide links.
SEO_PILLAR_POSTS: list[dict] = [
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
<p>یعنی مسیر خرید شفاف از فروشگاه واقعی، با نوع ظرفیت مشخص — نه وعدهٔ مبهم. خلاصهٔ موضوع در <a href="/guides/legal-ps-accounts">اکانت قانونی پلی‌استیشن</a>.</p>
<h2>ظرفیت را با سبک لوترشوتینگ هماهنگ کنید</h2>
<p>اگر با دوست آنلاین بازی می‌کنید، معمولاً ظرفیت ۲ یا ۳ منطقی‌تر است. اگر بیشتر آفلاین و داستان می‌روید، جزئیات هر آفر را در جدول قیمت ببینید. راهنما: <a href="/guides/ps-account-capacities">ظرفیت ۱، ۲ و ۳</a>.</p>
<h2>مقایسه قیمت در Coremega</h2>
<p>در صفحهٔ <a href="/game/ps-borderlands4">قیمت اکانت Borderlands 4</a> فروشگاه‌ها را یک‌جا ببینید. رتبهٔ قیمت دستکاری نمی‌شود؛ خرید در سایت همان فروشگاه انجام می‌شود.</p>
<p>بعد از انتخاب ظرفیت، لینک «مشاهده در فروشگاه» را بزنید و قبل از پرداخت، موجودی و شرایط را دوباره بررسی کنید.</p>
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
    """No-op: capacity/SEO pillar posts must not pollute the news blog.

    Unpublishes any previously seeded original posts so the blog stays
    crawl-only news. Posts are never deleted (kept for history / SEO URLs).
    """
    emit = log or (lambda _msg: None)
    unpublished = (
        BlogPost.objects.filter(
            source_url__startswith=ORIGINAL_SOURCE_PREFIX,
            is_published=True,
        ).update(is_published=False)
    )
    if unpublished:
        emit(f'  seo blog: unpublished {unpublished} original pillar post(s)')
    return {
        'created': 0,
        'updated': 0,
        'unpublished': unpublished,
        'total': len(SEO_PILLAR_POSTS),
    }
