"""
Seed Coremega catalog, stores, capacities, offers, reviews.
Usage: python manage.py seed_coremega
"""
import json
from datetime import datetime
from pathlib import Path

from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.catalog.models import Game
from apps.marketplace.models import Store, Capacity, Offer, StoreGame, SyncMeta, SponsorAd
from apps.reviews.models import StoreReview


STORES = [
    {
        'id': 'yungcenter',
        'name': 'Yung Center',
        'name_fa': 'یانگ سنتر',
        'url': 'https://yungcenter.com/',
        'logo': '/stores/yungcenter.png',
        'crawler_key': 'yungcenter',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://yungcenter.com',
        'api_base_url': 'https://yungcenter.com/wp-json/wp/v2/product',
        'store_api_url': 'https://yungcenter.com/wp-json/wc/store/v1/products',
    },
    {
        'id': 'halagame',
        'name': 'HalaGame',
        'name_fa': 'حالا گیم',
        'url': 'https://halagame.ir/',
        'logo': '/stores/halagame.png',
        'crawler_key': 'halagame',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://halagame.ir',
        'api_base_url': 'https://halagame.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'hajigame',
        'name': 'HajiGame',
        'name_fa': 'حاجی گیم',
        'url': 'https://hajigame.ir/',
        'logo': '/stores/hajigame.png',
        'crawler_key': 'hajigame',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://hajigame.ir',
        'api_base_url': 'https://hajigame.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'gameparadise',
        'name': 'Game Paradise',
        'name_fa': 'گیم پارادایس',
        'url': 'https://gameparadise.ir/',
        'logo': '/stores/gameparadise.png',
        'crawler_key': 'gameparadise',
        'crawler_enabled': False,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://gameparadise.ir',
        'api_base_url': '',
    },
    {
        'id': 'nakhlmarket',
        'name': 'Nakhl Market',
        'name_fa': 'نخل مارکت',
        'url': 'https://nakhlmarket.com/',
        'logo': '/stores/nakhlmarket.png',
        'crawler_key': 'nakhlmarket',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://nakhlmarket.com',
        'api_base_url': 'https://nakhlmarket.com/wp-json/wp/v2/product',
        'store_api_url': 'https://nakhlmarket.com/wp-json/wc/store/v1/products',
    },
    {
        'id': 'gamesysshop',
        'name': 'GameSysShop',
        'name_fa': 'گیم سیستم',
        'url': 'https://gamesysshop.com/',
        'logo': '/stores/gamesysshop.png',
        'crawler_key': 'gamesysshop',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://gamesysshop.com',
        'api_base_url': 'https://gamesysshop.com/wp-json/wp/v2/product',
    },
    {
        'id': 'p4game',
        'name': 'P4Game',
        'name_fa': 'پی فور گیم',
        'url': 'https://p4game.net/',
        'logo': '/stores/p4game.png',
        'crawler_key': 'p4game',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://p4game.net',
        'api_base_url': 'https://p4game.net/wp-json/wp/v2/product',
    },
    {
        'id': 'parsconsole',
        'name': 'Pars Console',
        'name_fa': 'پارس کنسول',
        'url': 'https://parsconsole.com/',
        'logo': '/stores/parsconsole.png',
        'crawler_key': 'parsconsole',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://parsconsole.com',
        'api_base_url': 'https://parsconsole.com/wp-json/wp/v2/product',
    },
    {
        'id': 'pspro',
        'name': 'PS Pro',
        'name_fa': 'پی اس پرو',
        'url': 'https://pspro.ir/',
        'logo': '/stores/pspro.png',
        'crawler_key': 'pspro',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://pspro.ir',
        'api_base_url': 'https://pspro.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'cdkeyshare',
        'name': 'CD Key Share',
        'name_fa': 'سی دی کی شیر',
        'url': 'https://www.cdkeyshare.ir/',
        'logo': '/stores/cdkeyshare.png',
        'crawler_key': 'cdkeyshare',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://www.cdkeyshare.ir',
        'api_base_url': 'https://www.cdkeyshare.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'dragonshop',
        'name': 'Dragon Shop',
        'name_fa': 'دراگون شاپ',
        'url': 'https://dragon-shop.ir/',
        'logo': '/stores/dragonshop.png',
        'crawler_key': 'dragonshop',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://dragon-shop.ir',
        'api_base_url': 'https://dragon-shop.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'vgstore',
        'name': 'VG Store',
        'name_fa': 'وی جی استور',
        'url': 'https://vg-store.ir/',
        'logo': '/stores/vgstore.png',
        'crawler_key': 'vgstore',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://vg-store.ir',
        'api_base_url': 'https://vg-store.ir/wp-json/wp/v2/product',
    },
    {
        'id': 'gameplayiran',
        'name': 'GameplayIran',
        'name_fa': 'گیم پلی ایران',
        'url': 'https://game-play-iran.com/',
        'logo': '',
        'crawler_key': 'gameplayiran',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://game-play-iran.com',
        'api_base_url': 'https://game-play-iran.com/wp-json/wp/v2/product',
        'store_api_url': 'https://game-play-iran.com/wp-json/wc/store/v1/products',
    },
    {
        'id': 'ruppellgame',
        'name': 'Ruppel Game',
        'name_fa': 'روپل گیم',
        'url': 'https://ruppellgame.com/',
        'logo': '/stores/ruppellgame.png',
        'crawler_key': 'ruppellgame',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://ruppellgame.com',
        'api_base_url': 'https://ruppellgame.com/wp-json/wp/v2/product',
        'store_api_url': 'https://ruppellgame.com/wp-json/wc/store/v1/products',
    },
    {
        'id': 'gameon1',
        'name': 'Game On',
        'name_fa': 'گیم‌آن',
        'url': 'https://gameon1.ir/',
        'logo': '/stores/gameon1.png',
        'crawler_key': 'gameon1',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://gameon1.ir',
        'api_base_url': 'https://gameon1.ir/wp-json/wp/v2/product',
        'store_api_url': 'https://gameon1.ir/wp-json/wc/store/v1/products',
    },
    {
        'id': 'gameor',
        'name': 'Gameor',
        'name_fa': 'گیمور',
        'url': 'https://gameor.ir/',
        'logo': '/stores/gameor.png',
        'crawler_key': 'gameor',
        'crawler_enabled': True,
        'referral_param': 'ref',
        'referral_code': 'coremega',
        'origin_url': 'https://gameor.ir',
        'api_base_url': 'https://gameor.ir/wp-json/wp/v2/product',
        'store_api_url': 'https://gameor.ir/wp-json/wc/store/v1/products',
    },
]

CAPACITIES = [
    {
        'id': 3,
        'label': 'ظرفیت ۳ · فقط آنلاین',
        'short': 'فقط آنلاین',
        'description': 'بازی فقط با اتصال اینترنت اجرا می‌شود؛ معمولاً ارزان‌ترین گزینه برای تجربه آنلاین است.',
        'sort_order': 1,
    },
    {
        'id': 2,
        'label': 'ظرفیت ۲ · آنلاین و آفلاین',
        'short': 'آنلاین و آفلاین',
        'description': 'پیشنهاد اصلی بیشتر گیمرها: هم آفلاین و هم آنلاین بدون قفل شدن بازی.',
        'sort_order': 2,
    },
    {
        'id': 1,
        'label': 'ظرفیت ۱ · فقط آفلاین',
        'short': 'فقط آفلاین',
        'description': 'مناسب بازی کوتاه‌مدت آفلاین؛ با اتصال به اینترنت ممکن است بازی قفل شود.',
        'sort_order': 3,
    },
]

GAMES = [
    {
        'id': 'ps-ac-shadows',
        'title': "Assassin's Creed Shadows",
        'title_fa': 'اسسینز کرید شدوز',
        'console': 'playstation',
        'platforms': ['ps5'],
        'release_year': 2025,
        'trending': True,
        'featured': True,
        'score': 81,
        'legal_account': True,
        'banner': '/banners/assassins-creed-shadows.webp',
        'cover': '/covers/ps-ac-shadows.jpg',
        'description': 'در ژاپن فئودال اواخر قرن شانزدهم و دوران سنگوکو، داستان Assassin’s Creed Shadows روایت درهم‌تنیدهٔ دو قهرمان است: نائوه، شینوبیِ ایگا که به‌دنبال انتقام و بازیابی میراث پدری‌اش است، و یاسوکه، سامورایی افسانه‌ای آفریقایی‌تبار در خدمت اودا نوبوناگا. این دو که ابتدا در دو جبهه قرار دارند، به‌تدریج هم‌پیمان می‌شوند تا در میانهٔ جنگ‌های وحدت‌بخشی ژاپن، با سازمان مرموزی به نام شین‌باکوفو و توطئهٔ تمپلارها روبه‌رو شوند و برادری اساسین‌های ژاپن را از نو بسازند.',
    },
    {
        'id': 'ps-borderlands4',
        'title': 'Borderlands 4',
        'title_fa': 'بوردرلندز ۴',
        'console': 'playstation',
        'platforms': ['ps5'],
        'release_year': 2025,
        'trending': True,
        'featured': True,
        'score': 81,
        'legal_account': True,
        'banner': '/banners/borderlands-4.webp',
        'cover': '/covers/ps-borderlands4.jpg',
        'description': 'Borderlands 4 شما را دوباره به دنیای آشوب‌زده و طنزآمیز سری می‌برد؛ جایی که شکارچیان والت روی سیاره‌ای تازه با تهدیدی بزرگ و دیکتاتوری خطرناک روبه‌رو می‌شوند. داستان ترکیبی از تیراندازی اول‌شخص، لووت بی‌پایان، خیانت، انفجار و شوخی‌های همیشگی فرنچایز است و بازیکنان را در مأموریت‌هایی پرهرج‌ومرج برای نجات (یا غارت) این جهان جدید غرق می‌کند.',
    },
    {
        'id': 'ps-doom-dark-ages',
        'title': 'Doom: The Dark Ages',
        'title_fa': 'دوم: دارک ایجز',
        'console': 'playstation',
        'platforms': ['ps5'],
        'release_year': 2025,
        'trending': True,
        'featured': True,
        'score': 83,
        'legal_account': True,
        'banner': '/banners/doom-dark-ages.webp',
        'cover': '/covers/ps-doom-dark-ages.jpg',
        'description': 'Doom: The Dark Ages پیش‌درآمدی بر Doom ۲۰۱۶ است و دورانی را روایت می‌کند که Doom Slayer هنوز سلاح افسانه‌ای Night Sentinels و Maykrها در جنگ قرون‌وسطایی‌مانند علیه جهنم است. در این حماسهٔ تاریک، اسلایر با شاهزادهٔ دوزخ آهزرک و خیانت نیروهای به‌ظاهر متحدش روبه‌رو می‌شود؛ نبردی خونین که افسانهٔ نابودگر شیاطین را شکل می‌دهد و راه را برای رویدادهای نسخه‌های بعدی هموار می‌کند.',
    },
    {
        'id': 'ps-mk1-definitive',
        'title': 'Mortal Kombat 1: Definitive Edition',
        'title_fa': 'مورتال کامبت ۱: نسخه قطعی',
        'console': 'playstation',
        'platforms': ['ps5'],
        'release_year': 2024,
        'trending': True,
        'featured': True,
        'score': 83,
        'legal_account': True,
        'banner': '/banners/mortal-kombat-1.webp',
        'cover': '/covers/ps-mk1-definitive.jpg',
        'description': 'در Mortal Kombat 1، لیو کنگ پس از تبدیل‌شدن به خدای آتش، خط زمانی تازه‌ای می‌سازد تا تعادل قلمروها حفظ شود. جنگجویان افسانه‌ای با سرنوشت‌ها و روابطی متفاوت گرد هم می‌آیند و تورنمنت مرگبار مورتال کامبت بار دیگر آغاز می‌شود. نسخه Definitive Edition کامل‌ترین تجربهٔ این ری‌بوت را با داستان سینمایی، مبارزان پایه و مهمان و محتوای پس از عرضه ارائه می‌دهد.',
    },
    {'id': 'ps-gta6', 'title': 'Grand Theft Auto VI', 'title_fa': 'بازی GTA VI (6)', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2026, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-gta6-v2.webp', 'banner': '', 'description': 'Grand Theft Auto VI داستان را به ایالت خیالی لئونیدا و شهر ویس‌سیتی می‌برد؛ جایی که زوج جنایتکار لوسیا و جیسون درگیر شبکه‌ای از قدرت، فساد، سرقت و بقا می‌شوند.'},
    {'id': 'ps-spiderman2', 'title': "Marvel's Spider-Man 2", 'title_fa': 'اسپایدرمن ۲', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2023, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-spiderman2.jpg', 'banner': '', 'description': 'در Marvel’s Spider-Man 2، پیتر پارکر و مایلز مورالز هم‌زمان از نیویورک محافظت می‌کنند؛ در حالی که تهدید Venom و بازگشت کرِیون، شهر را به آشوب می‌کشد.'},
    {'id': 'ps-godofwar', 'title': 'God of War Ragnarök', 'title_fa': 'خدای جنگ رگناروک', 'console': 'playstation', 'platforms': ['ps5', 'ps4'], 'release_year': 2022, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-godofwar.jpg', 'banner': '', 'description': 'God of War Ragnarök ادامهٔ سفر کریتوس و آترئوس در سرزمین‌های نوردیک است؛ جایی که پیشگویی رگناروک به واقعیت نزدیک می‌شود.'},
    {'id': 'ps-lastus2', 'title': 'The Last of Us Part II', 'title_fa': 'آخرین بازمانده از ما ۲', 'console': 'playstation', 'platforms': ['ps5', 'ps4'], 'release_year': 2020, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-lastus2.jpg', 'banner': '', 'description': 'The Last of Us Part II چند سال پس از بخش اول، الی را در مسیری تلخ از خشم، انتقام و پیامدهای خشونت دنبال می‌کند.'},
    {'id': 'ps-horizon', 'title': 'Horizon Forbidden West', 'title_fa': 'هورایزن فوربیدن وست', 'console': 'playstation', 'platforms': ['ps5', 'ps4'], 'release_year': 2022, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-horizon.jpg', 'banner': '', 'description': 'در Horizon Forbidden West، آلی به غرب ممنوعه سفر می‌کند تا راز طاعونی را که زمین را تهدید می‌کند کشف کند.'},
    {'id': 'ps-ff16', 'title': 'Final Fantasy XVI', 'title_fa': 'فاینال فانتزی ۱۶', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2023, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-ff16.jpg', 'banner': '', 'description': 'Final Fantasy XVI در قلمرو والیستیا جریان دارد؛ سرزمینی درگیر جنگ بر سر کریستال‌ها و قدرت دومینانت‌ها.'},
    {'id': 'ps-demon', 'title': "Demon's Souls", 'title_fa': 'دیمنز سولز', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2020, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-demon.jpg', 'banner': '', 'description': 'در Demon’s Souls (ریمیک)، پادشاهی بوله‌تاریا پس از بیدار شدن جادوی کهنِ روح به تباهی کشیده شده است.'},
    {'id': 'ps-ratchet', 'title': 'Ratchet & Clank: Rift Apart', 'title_fa': 'رچت و کلنک: ریفت اپارت', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2021, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-ratchet.jpg', 'banner': '', 'description': 'Ratchet & Clank: Rift Apart داستان لمباردی رچت و رباتِ همراه‌اش کلنک را در میان جهان‌های موازی دنبال می‌کند.'},
    {'id': 'ps-gt7', 'title': 'Gran Turismo 7', 'title_fa': 'گران توریسمو ۷', 'console': 'playstation', 'platforms': ['ps5', 'ps4'], 'release_year': 2022, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-gt7.jpg', 'banner': '', 'description': 'Gran Turismo 7 بیش از یک مسابقه، شبیه‌سازی جامع فرهنگ خودرو است.'},
    {'id': 'ps-astro', 'title': 'Astro Bot', 'title_fa': 'آسترو بات', 'console': 'playstation', 'platforms': ['ps5'], 'release_year': 2024, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/ps-astro.jpg', 'banner': '', 'description': 'در Astro Bot، ربات کوچک آسترو برای نجات دوستان گم‌شده‌اش در کهکشان به ماجراجویی می‌رود.'},
    {'id': 'xb-halo', 'title': 'Halo Infinite', 'title_fa': 'هیلو اینفینیت', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2021, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-halo.jpg', 'banner': '', 'description': 'Halo Infinite مسترچیف را پس از شکست بزرگ، تنها روی حلقهٔ زتا هالو رها می‌کند.'},
    {'id': 'xb-forza', 'title': 'Forza Horizon 5', 'title_fa': 'فورزا هورایزن ۵', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2021, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-forza.jpg', 'banner': '', 'description': 'Forza Horizon 5 جشنوارهٔ هورایزن را به مکزیک می‌برد.'},
    {'id': 'xb-starfield', 'title': 'Starfield', 'title_fa': 'استارفیلد', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2023, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-starfield.jpg', 'banner': '', 'description': 'Starfield شما را به سال ۲۳۳۰ و رقابت شرکت‌های فضایی می‌برد.'},
    {'id': 'xb-gears', 'title': 'Gears 5', 'title_fa': 'گیرز ۵', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2019, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-gears.jpg', 'banner': '', 'description': 'Gears 5 کِیت دیاز را در مرکز داستان قرار می‌دهد.'},
    {'id': 'xb-sea', 'title': 'Sea of Thieves', 'title_fa': 'سی آو تیوز', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2018, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-sea.jpg', 'banner': '', 'description': 'Sea of Thieves اقیانوس‌های مشترک را صحنهٔ ماجراجویی دزدان دریایی می‌کند.'},
    {'id': 'xb-flight', 'title': 'Microsoft Flight Simulator', 'title_fa': 'مایکروسافت فلایت سیمولاتور', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2020, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-flight.jpg', 'banner': '', 'description': 'Microsoft Flight Simulator شبیه‌سازی زندهٔ پرواز بر فراز زمین واقعی است.'},
    {'id': 'xb-ori', 'title': 'Ori and the Will of the Wisps', 'title_fa': 'اوری و اراده‌ی ویسپ‌ها', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2020, 'trending': False, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-ori.jpg', 'banner': '', 'description': 'Ori and the Will of the Wisps داستان اوری، روح کوچک جنگل، را ادامه می‌دهد.'},
    {'id': 'xb-doom', 'title': 'DOOM Eternal', 'title_fa': 'دوم اترنال', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2020, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-doom.jpg', 'banner': '', 'description': 'در DOOM Eternal، Doom Slayer به جنگ تمام‌عیار با جهنم برمی‌خیزد.'},
    {'id': 'xb-indiana', 'title': 'Indiana Jones and the Great Circle', 'title_fa': 'ایندینانا جونز و دایره بزرگ', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2024, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-indiana.jpg', 'banner': '', 'description': 'Indiana Jones and the Great Circle شما را در سال ۱۹۳۷ کنار ایندیانا جونز می‌گذارد.'},
    {'id': 'xb-senua', 'title': "Senua's Saga: Hellblade II", 'title_fa': 'هل‌بلید ۲', 'console': 'xbox', 'platforms': ['xbox'], 'release_year': 2024, 'trending': True, 'featured': False, 'score': None, 'legal_account': True, 'cover': '/covers/xb-senua.jpg', 'banner': '', 'description': 'Senua’s Saga: Hellblade II سفر سنوا را در ایسلند تاریک و اسطوره‌ای ادامه می‌دهد.'},
]

SPONSOR_ADS = [
    {
        'id': 'sponsor-halagame',
        'store_id': 'halagame',
        'banner': '/banners/sponsor-halagame.webp',
        'title': 'HalaGame',
        'title_fa': 'حالا گیم',
        'label': 'اسپانسر',
        'duration_days': 10,
        'is_active': True,
        'sort_order': 1,
    },
    {
        'id': 'sponsor-hajigame',
        'store_id': 'hajigame',
        'banner': '/banners/sponsor-hajigame.webp',
        'title': 'HajiGame',
        'title_fa': 'حاجی گیم',
        'label': 'اسپانسر',
        'duration_days': 10,
        'is_active': True,
        'sort_order': 2,
    },
    {
        'id': 'sponsor-yungcenter',
        'store_id': 'yungcenter',
        'banner': '/banners/sponsor-yungcenter.webp',
        'title': 'Yung Center',
        'title_fa': 'یانگ سنتر',
        'label': 'اسپانسر',
        'duration_days': 10,
        'is_active': True,
        'sort_order': 3,
    },
    {
        'id': 'sponsor-gameparadise',
        'store_id': 'gameparadise',
        'banner': '/banners/sponsor-gameparadise.webp',
        'title': 'Game Paradise',
        'title_fa': 'گیم پارادایس',
        'label': 'اسپانسر',
        'duration_days': 10,
        'is_active': True,
        'sort_order': 4,
    },
]


REVIEWS = [
    {'store_id': 'halagame', 'author': 'مهدی', 'rating': 3, 'date_label': '1404/10/12', 'text': 'این حالا گیم یه زمانی بازی‌هاش خیلی خوش‌قیمت بود ولی الان خیلی رفته بالا.'},
    {'store_id': 'halagame', 'author': 'سارا', 'rating': 5, 'date_label': '1404/09/28', 'text': 'پشتیبانی‌شون سریع جواب داد و ظرفیت رو دقیق توضیح دادن. خرید بدون دردسر بود.'},
    {'store_id': 'halagame', 'author': 'آرین', 'rating': 4, 'date_label': '1404/08/03', 'text': 'تحویل اکانت طول کشید حدود یک روز، ولی در نهایت اوکی بود. قیمت متوسط بازار.'},
    {'store_id': 'hajigame', 'author': 'نیما', 'rating': 4, 'date_label': '1404/11/02', 'text': 'حاجی‌گیم موجودی بعضی عنوان‌هاش بهتره، مخصوصاً ظرفیت ۳. کاش تنوع ظرفیت ۱ بیشتر بود.'},
    {'store_id': 'hajigame', 'author': 'مریم', 'rating': 2, 'date_label': '1404/07/19', 'text': 'صفحه‌شون شلوغه و پیدا کردن نسخهٔ درست کمی سخته، ولی خود اکانت درست کار کرد.'},
    {'store_id': 'hajigame', 'author': 'پویا', 'rating': 5, 'date_label': '1404/10/21', 'text': 'برای چند تا بازی پشت‌سرهم سفارش دادم؛ همه رو درست فعال کردن. راضی‌ام.'},
    {'store_id': 'yungcenter', 'author': 'کیان', 'rating': 5, 'date_label': '1404/11/15', 'text': 'یانگ‌سنتر راهنمای نصب ظرفیت‌هاش عالیه. برای تازه‌کارها خیلی کمک‌کننده‌ست.'},
    {'store_id': 'yungcenter', 'author': 'الهام', 'rating': 3, 'date_label': '1404/06/08', 'text': 'قیمت‌ها گاهی از بقیه بالاتره، ولی موجودی عنوان‌های جدید معمولاً زودتر می‌اد.'},
    {'store_id': 'yungcenter', 'author': 'رضا', 'rating': 4, 'date_label': '1404/09/01', 'text': 'خریدم ظرفیت ۲ بود و آفلاین درست کار کرد. پشتیبانی تلگرامشون پاسخگو بود.'},
    {'store_id': 'nakhlmarket', 'author': 'حسین', 'rating': 4, 'date_label': '1404/10/05', 'text': 'نخل‌مارکت ظاهر سایت تمیزتری داره و انتخاب ظرفیت واضحه. قیمت‌ها رقابتیه.'},
    {'store_id': 'nakhlmarket', 'author': 'فاطمه', 'rating': 5, 'date_label': '1404/08/27', 'text': 'اولین خریدم از نخل بود؛ اکانت قانونی رو سریع تحویل دادن و مشکل لایسنس نداشتم.'},
    {'store_id': 'nakhlmarket', 'author': 'امیر', 'rating': 2, 'date_label': '1404/05/14', 'text': 'یه بار موجودی نشون می‌داد ولی موقع تسویه ناموجود شد. بعدش جایگزین کردن ولی زمان‌بر بود.'},
]


class Command(BaseCommand):
    help = 'Seed stores, capacities, games, and reviews (prices come from live crawl)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--with-offers-snapshot',
            action='store_true',
            help='DEPRECATED: load offers.live.json snapshot (prefer sync_store_offers)',
        )
        parser.add_argument(
            '--clear-offers',
            action='store_true',
            help='Delete all offers so the next crawl is the only source of prices',
        )

    def handle(self, *args, **options):
        for row in STORES:
            Store.objects.update_or_create(id=row['id'], defaults=row)
        self.stdout.write(self.style.SUCCESS(f'Stores: {Store.objects.count()}'))

        for row in CAPACITIES:
            Capacity.objects.update_or_create(id=row['id'], defaults=row)
        self.stdout.write(self.style.SUCCESS(f'Capacities: {Capacity.objects.count()}'))

        for row in GAMES:
            existing = Game.objects.filter(id=row['id']).first()
            defaults = dict(row)
            # Admin-uploaded covers/banners are source of truth — never clobber.
            if existing:
                for media_key in ('cover', 'banner'):
                    cur = (getattr(existing, media_key, '') or '').strip()
                    if cur and (
                        cur.startswith('/media/')
                        or cur.startswith('http://')
                        or cur.startswith('https://')
                    ):
                        defaults.pop(media_key, None)
            Game.objects.update_or_create(id=row['id'], defaults=defaults)
        self.stdout.write(self.style.SUCCESS(f'Games: {Game.objects.count()}'))

        created = 0
        skipped = 0
        if options.get('clear_offers') or not options.get('with_offers_snapshot'):
            # Default: do not inject snapshot/mock prices — crawl is source of truth
            if options.get('clear_offers'):
                deleted, _ = Offer.objects.all().delete()
                self.stdout.write(self.style.WARNING(f'Cleared offers: {deleted}'))
            else:
                self.stdout.write(
                    self.style.WARNING(
                        'Skipped offer snapshot (run: python manage.py sync_store_offers)'
                    )
                )
        else:
            seed_path = (
                Path(__file__).resolve().parents[4]
                / 'scripts'
                / 'seed_data'
                / 'offers.live.json'
            )
            if not seed_path.exists():
                seed_path = (
                    Path(__file__).resolve().parents[5] / 'src' / 'data' / 'offers.live.json'
                )
            offers_payload = {'offers': [], 'syncedAt': None}
            if seed_path.exists():
                offers_payload = json.loads(seed_path.read_text(encoding='utf-8'))

            Offer.objects.all().delete()
            for row in offers_payload.get('offers', []):
                game_id = row.get('gameId')
                store_id = row.get('storeId')
                capacity_id = int(row.get('capacity') or 3)
                if not Game.objects.filter(id=game_id).exists():
                    skipped += 1
                    continue
                if not Store.objects.filter(id=store_id).exists():
                    skipped += 1
                    continue
                if not Capacity.objects.filter(id=capacity_id).exists():
                    skipped += 1
                    continue
                store_game, _ = StoreGame.objects.get_or_create(
                    store_id=store_id,
                    game_id=game_id,
                    defaults={'is_active': True},
                )
                Offer.objects.create(
                    store_game=store_game,
                    game_id=game_id,
                    store_id=store_id,
                    capacity_id=capacity_id,
                    price=int(row['price']),
                    in_stock=bool(row.get('inStock', True)),
                    product_url=row.get('productUrl') or '',
                    product_title=row.get('productTitle') or '',
                    synced_at=timezone.now(),
                )
                created += 1
            self.stdout.write(self.style.SUCCESS(f'Offers: {created} (skipped {skipped})'))

            synced_at = offers_payload.get('syncedAt')
            dt = parse_datetime(synced_at) if synced_at else timezone.now()
            if dt and timezone.is_naive(dt):
                dt = timezone.make_aware(dt)
            SyncMeta.objects.update_or_create(
                key='offers',
                defaults={
                    'synced_at': dt or timezone.now(),
                    'offer_count': created,
                    'note': 'seed_coremega',
                },
            )

        StoreReview.objects.all().delete()
        for row in REVIEWS:
            StoreReview.objects.create(**row, is_published=True)
        self.stdout.write(self.style.SUCCESS(f'Reviews: {StoreReview.objects.count()}'))

        today = timezone.localdate()
        for row in SPONSOR_ADS:
            store_id = row['store_id']
            if not Store.objects.filter(id=store_id).exists():
                self.stdout.write(self.style.WARNING(f'Skip sponsor ad — missing store {store_id}'))
                continue
            SponsorAd.objects.update_or_create(
                id=row['id'],
                defaults={
                    'store_id': store_id,
                    'banner': row['banner'],
                    'title': row['title'],
                    'title_fa': row['title_fa'],
                    'label': row.get('label') or 'اسپانسر',
                    'link_url': row.get('link_url') or '',
                    'contract_date': row.get('contract_date') or today,
                    'duration_days': row.get('duration_days', 10),
                    'is_active': row.get('is_active', True),
                    'sort_order': row.get('sort_order', 0),
                },
            )
        self.stdout.write(self.style.SUCCESS(f'Sponsor ads: {SponsorAd.objects.count()}'))
        self.stdout.write(self.style.SUCCESS('Seed complete.'))
