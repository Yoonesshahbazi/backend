"""Persian game titles via curated map + Iranian gaming word dictionary.

No Google translate and no letter-by-letter phonetics.
If any English token is unknown, ``title_fa`` stays empty for manual review.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from dataclasses import dataclass

logger = logging.getLogger(__name__)

_PERSIAN_RE = re.compile(r'[\u0600-\u06FF]')
_DIGIT_FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')

# Full-title overrides (highest priority). Keys are normalized via ``_norm_key``.
_KNOWN_TITLE_FA: dict[str, str] = {
    "marvel's spider-man 2": 'مارولز اسپایدرمن ۲',
    'marvels spider-man 2': 'مارولز اسپایدرمن ۲',
    'spider-man 2': 'اسپایدرمن ۲',
    "marvel's spider-man game of the year edition": 'مارولز اسپایدرمن گیم آف د ییر',
    "marvel's wolverine": 'مارولز ولورین',
    'god of war ragnarök': 'گاد آف وار رگناروک',
    'god of war ragnarok': 'گاد آف وار رگناروک',
    'god of war iii remastered': 'گاد آف وار ۳ ریمسترد',
    'god of war sons of sparta': 'گاد آف وار سانز آف اسپارت',
    'the last of us part ii': 'د لاست آف آس پارت ۲',
    'the last of us part 2': 'د لاست آف آس پارت ۲',
    'the last of us part ii remastered': 'د لاست آف آس پارت ۲ ریمسترد',
    'the last of us part i': 'د لاست آف آس پارت ۱',
    'horizon forbidden west': 'هورایزن فوربیدن وست',
    'final fantasy xvi': 'فاینال فانتزی ۱۶',
    "demon's souls": 'دیمنز سولز',
    'ratchet & clank: rift apart': 'رچت اند کلنک: ریفت اپارت',
    'gran turismo 7': 'گران توریسمو ۷',
    'astro bot': 'آسترو بات',
    'halo infinite': 'هیلو اینفینیت',
    'forza horizon 5': 'فورزا هورایزن ۵',
    'forza horizon 5 standard edition': 'فورزا هورایزن ۵ استاندارد ادیشن',
    'starfield': 'استارفیلد',
    'stellar blade': 'استلار بلید',
    'gears 5': 'گیرز ۵',
    'gears of war reloaded': 'گیرز آف وار ریلودد',
    'sea of thieves': 'سی آف تیوز',
    'microsoft flight simulator': 'مایکروسافت فلایت سیمولاتور',
    'microsoft flight simulator 2024': 'مایکروسافت فلایت سیمولاتور ۲۰۲۴',
    'ori and the will of the wisps': 'اوری اند د ویل آف د ویسپس',
    'doom eternal': 'دوم اترنال',
    'doom: the dark ages': 'دوم: د دارک ایجز',
    'indiana jones and the great circle': 'ایندینانا جونز اند د گریت سرکل',
    "senua's saga: hellblade ii": 'سه‌نوا ساگا: هل‌بلید ۲',
    "senua's sega: hellblade ii": 'سه‌نوا ساگا: هل‌بلید ۲',
    'grand theft auto vi': 'جی‌تی‌ای ۶',
    'gta vi': 'جی‌تی‌ای ۶',
    'gta 6': 'جی‌تی‌ای ۶',
    'gta v': 'جی‌تی‌ای ۵',
    'gta vi standard edition': 'جی‌تی‌ای ۶ استاندارد ادیشن',
    'gta vi ultimate edition': 'جی‌تی‌ای ۶ آلتیمیت ادیشن',
    'ea sports fc 25': 'ای‌ای اسپورتس اف‌سی ۲۵',
    'ea sports fc 26': 'ای‌ای اسپورتس اف‌سی ۲۶',
    'ea sports fc 27': 'فیفا ۲۷',
    'ea sports fc 27 ultimate edition': 'فیفا ۲۷ آلتیمیت ادیشن',
    'ea sports fc 27 ultimate plus edition': 'فیفا ۲۷ آلتیمیت پلاس ادیشن',
    'ea sports fc26 standard edition': 'ای‌ای اسپورتس اف‌سی ۲۶ استاندارد ادیشن',
    'fc 25': 'اف‌سی ۲۵',
    'fc 26': 'اف‌سی ۲۶',
    'fc 27': 'فیفا ۲۷',
    'borderlands 4': 'بوردرلندز ۴',
    "assassin's creed shadows": 'اسسینز کرید شدوز',
    'assassins creed shadows': 'اسسینز کرید شدوز',
    "assassin's creed valhalla": 'اسسینز کرید والهالا',
    "assassin's creed mirage deluxe edition": 'اسسینز کرید میراژ دلوکس ادیشن',
    "assassin's creed iii: remastered": 'اسسینز کرید ۳ ریمسترد',
    "assassin's creed rogue remastered": 'اسسینز کرید روگ ریمسترد',
    "assassin's creed black flag resynced": 'اسسینز کرید بلک فلگ ریسینکد',
    "assassin's creed black flag resynced deluxe edition": 'اسسینز کرید بلک فلگ ریسینکد دلوکس',
    "assassin's creed iv black flag": 'اسسینز کرید ۴ بلک فلگ',
    'mortal kombat 1': 'مورتال کامبت ۱',
    'mortal kombat 1: definitive edition': 'مورتال کامبت ۱ دفینیتیو ادیشن',
    'mortal kombat 1 khaos reigns kollection': 'مورتال کامبت ۱ کی‌آس رینز کالکشن',
    'mortal kombat 11 ultimate full dlc': 'مورتال کامبت ۱۱ آلتیمیت فول DLC',
    'mortal kombat x': 'مورتال کامبت ۱۰',
    'red dead redemption': 'رد دد ریدمپشن',
    'red dead redemption 1': 'رد دد ریدمپشن ۱',
    'red dead redemption 2: ultimate edition': 'رد دد ریدمپشن ۲ آلتیمیت ادیشن',
    'resident evil village': 'رزیدنت اویل ویلیج',
    'resident evil village gold edition': 'رزیدنت اویل ویلیج گلد ادیشن',
    'resident evil 5': 'رزیدنت اویل ۵',
    'resident evil 7 biohazard': 'رزیدنت اویل ۷ بایوهازارد',
    'resident evil requiem': 'رزیدنت اویل ریکوییم',
    'resident evil 9 requiem deluxe edition': 'رزیدنت اویل ۹ ریکوییم دلوکس ادیشن',
    'minecraft': 'ماین‌کرافت',
    'cyberpunk 2077': 'سایبرپانک ۲۰۷۷',
    'batman: arkham knight': 'بتمن: آرکام نایت',
    'days gone': 'دیز گان',
    'days gone remastered': 'دیز گان ریمسترد',
    'alan wake 2': 'الن ویک ۲',
    'tekken 7': 'تکن ۷',
    'tekken 8': 'تکن ۸',
    'lego': 'لگو',
    'control': 'کنترل',
    'it takes two': 'ایت تیکس تو',
    'ghost of tsushima directors cut': 'گست آف تسوشیما دایرکتورز کات',
    "ghost of tsushima director's cut": 'گست آف تسوشیما دایرکتورز کات',
    'ghost of yotei': 'گست آف یوتی',
    'ghost of yōtei': 'گست آف یوتی',
    'uncharted: legacy of thieves collection': 'انچارتد: لگاسی آف تیوز کالکشن',
    'shadow of the colossus': 'شدو آف د کولوسوس',
    'sekiro : shadows die twice': 'سکیرو: شدوز دای توایس',
    'sekiro: shadows die twice': 'سکیرو: شدوز دای توایس',
}

# Multi-word phrases — longest match first. Channel / store style.
_PHRASE_FA: dict[str, str] = {
    'call of duty': 'کال آف دیوتی',
    'resident evil': 'رزیدنت اویل',
    'black ops': 'بلک آپس',
    'modern warfare': 'مدرن وارفر',
    "assassin's creed": 'اسسینز کرید',
    'assassins creed': 'اسسینز کرید',
    'grand theft auto': 'گرند تف آتو',
    'need for speed': 'نید فور اسپید',
    'red dead redemption': 'رد دد ریدمپشن',
    'ghost of tsushima': 'گست آف تسوشیما',
    'last of us': 'لاست آف آس',
    'god of war': 'گاد آف وار',
    'sea of thieves': 'سی آف تیوز',
    'spider-man': 'اسپایدرمن',
    'spider man': 'اسپایدرمن',
    'mortal kombat': 'مورتال کامبت',
    'far cry': 'فار کرای',
    'watch dogs': 'واچ داگز',
    'star wars': 'استار وارز',
    'stellar blade': 'استلار بلید',
    'final fantasy': 'فاینال فانتزی',
    'tomb raider': 'تامب ریدر',
    'dying light': 'داینگ لایت',
    'silent hill': 'سایلنت هیل',
    'middle-earth': 'میدل‌ارث',
    'middle earth': 'میدل‌ارث',
    'prince of persia': 'پرنس آف پرشیا',
    'ratchet & clank': 'رچت اند کلنک',
    'ratchet and clank': 'رچت اند کلنک',
    'one piece': 'وان پیس',
    'monster hunter': 'مانستر هانتر',
    'ea sports fc': 'ای‌ای اسپورتس اف‌سی',
    'ea sports': 'ای‌ای اسپورتس',
    'game pass': 'گیم پس',
    'death stranding': 'دث استرندینگ',
    'plague tale': 'پلیگ تیل',
    'black myth': 'بلک میث',
    'like a dragon': 'لایک اِ دراگون',
    'street fighter': 'استریت فایتر',
    'tony hawk': 'تونی هاک',
    'pro skater': 'پرو اسکیتر',
    'ghost recon': 'گست ریکان',
    "tom clancy's": 'تام کلینسیز',
    'tom clancys': 'تام کلینسیز',
    'cold war': 'کلد وار',
    'cross-gen': 'کراس‌جن',
    'cross gen': 'کراس‌جن',
    "director's cut": 'دایرکتورز کات',
    'directors cut': 'دایرکتورز کات',
    'game of the year': 'گیم آف د ییر',
    'will of the wisps': 'ویل آف د ویسپس',
    'rift apart': 'ریفت اپارت',
    'forbidden west': 'فوربیدن وست',
    'dark ages': 'دارک ایجز',
    'great circle': 'گریت سرکل',
    'nitro-fueled': 'نیترو فیولد',
    'nitro fueled': 'نیترو فیولد',
    'hot pursuit': 'هات پرسوییت',
    'fallen order': 'فالن اردر',
    'jedi survivor': 'جدای سوروایور',
    'shadow of war': 'شدو آف وار',
    'shadow of the colossus': 'شدو آف د کولوسوس',
    'it takes two': 'ایت تیکس تو',
    'back 4 blood': 'بک ۴ بلاد',
    'days gone': 'دیز گان',
    'alan wake': 'الن ویک',
    'arkham knight': 'آرکام نایت',
    'crash bandicoot': 'کرش بندیکوت',
    'crash team racing': 'کرش تیم ریسینگ',
    'team racing': 'تیم ریسینگ',
    'immortals fenyx rising': 'ایمور تالز فینیکس رایزینگ',
    'fenyx rising': 'فینیکس رایزینگ',
    'world of assassination': 'ورلد آف اسیسینیشن',
    'hogwarts legacy': 'هاگوارتز لگاسی',
    'flight simulator': 'فلایت سیمولاتور',
    'mount and blade': 'ماونت اند بلید',
    'path of exile': 'پث آف اگزایل',
    'kingdom come': 'کینگدام کام',
    'outer wilds': 'آوتر وایلدز',
    'outer worlds': 'آوتر ورلدز',
    'wild hunt': 'وایلد هانت',
    'the witcher': 'د ویچر',
    'legacy of thieves': 'لگاسی آف تیوز',
    'ninja gaiden': 'نینجا گایدن',
    'ghost of yotei': 'گست آف یوتی',
    'heart of chernobyl': 'هارت آف چرنوبیل',
    'shadows die twice': 'شدوز دای توایس',
    'rebirth of souls': 'ریبرث آف سولز',
    'art of vengeance': 'آرت آف ونجنس',
    'lost crown': 'لاست کراون',
    'new dawn': 'نیو دان',
    'hall of fame': 'هال آف فیم',
    'all star': 'آل استار',
    'khaos reigns': 'کی‌آس رینز',
    'last round': 'لاست راند',
    'dead or alive': 'دد اور الایو',
    'dead by daylight': 'دد بای دی‌لایت',
    'high on life': 'های آن لایف',
    'hi fi rush': 'های فای راش',
    'hifi rush': 'های فای راش',
    'lies of p': 'لایز آف پی',
    'lords of the fallen': 'لوردز آف د فالن',
    'lost in random': 'لاست این رندوم',
    'rise of the': 'رایز آف د',
    'age of empires': 'ایج آف امپایرز',
    'total war': 'توتال وار',
    'sid meier': 'سید مایر',
    "sid meier's": 'سید مایرز',
    'teenage mutant ninja turtles': 'نینجا لاک‌پشت‌های نوجوان',
    'splintered fate': 'اسپلینترد فیت',
    'what remains of edith finch': 'وات ریمینز آف ادیث فینچ',
    'casting of frank stone': 'کستینگ آف فرانک استون',
    'police simulator': 'پلیس سیمولاتور',
    'patrol officers': 'پاترول آفیسرز',
    'no fate': 'نو فیت',
    'zero company': 'زیرو کامپنی',
    'galactic racers': 'گالکتیک ریسرز',
    'classic collection': 'کلاسیک کالکشن',
    'vault edition': 'والت ادیشن',
    'palace edition': 'پلیس ادیشن',
    'gold edition': 'گلد ادیشن',
    'ultimate edition': 'آلتیمیت ادیشن',
    'deluxe edition': 'دلوکس ادیشن',
    'standard edition': 'استاندارد ادیشن',
    'definitive edition': 'دفینیتیو ادیشن',
    'legendary edition': 'لجندری ادیشن',
    'enhanced edition': 'انهنسد ادیشن',
    'complete edition': 'کامپلیت ادیشن',
    'ultimate plus edition': 'آلتیمیت پلاس ادیشن',
    'digital deluxe edition': 'دیجیتال دلوکس ادیشن',
    'warmastered edition': 'وارمسترد ادیشن',
    'game of the year edition': 'گیم آف د ییر ادیشن',
}

# Single-word lexicon
_WORD_FA: dict[str, str] = {
    'of': 'آف',
    'the': 'د',
    'and': 'اند',
    'for': 'فور',
    'in': 'این',
    'a': 'اِ',
    'by': 'بای',
    'or': 'اور',
    'vs': 'وی‌اس',
    'plus': 'پلاس',
    'edition': 'ادیشن',
    'deluxe': 'دلوکس',
    'ultimate': 'آلتیمیت',
    'definitive': 'دفینیتیو',
    'standard': 'استاندارد',
    'gold': 'گلد',
    'digital': 'دیجیتال',
    'bundle': 'باندل',
    'collection': 'کالکشن',
    'kollection': 'کالکشن',
    'trilogy': 'تریلوژی',
    'complete': 'کامپلیت',
    'legendary': 'لجندری',
    'enhanced': 'انهنسد',
    'remastered': 'ریمسترد',
    'remake': 'ریمیک',
    'reloaded': 'ریلودد',
    'resynced': 'ریسینکد',
    'dlc': 'DLC',
    'full': 'فول',
    'goty': 'گیم آف د ییر',
    'call': 'کال',
    'duty': 'دیوتی',
    'black': 'بلک',
    'ops': 'آپس',
    'modern': 'مدرن',
    'warfare': 'وارفر',
    'war': 'وار',
    'wars': 'وارز',
    'wwii': 'WWII',
    'resident': 'رزیدنت',
    'evil': 'اویل',
    'biohazard': 'بایوهازارد',
    'village': 'ویلیج',
    'requiem': 'ریکوییم',
    'assassin': 'اسسین',
    "assassin's": 'اسسینز',
    'assassins': 'اسسینز',
    'creed': 'کرید',
    'shadows': 'شدوز',
    'shadow': 'شدو',
    'valhalla': 'والهالا',
    'mirage': 'میراژ',
    'rogue': 'روگ',
    'flag': 'فلگ',
    'mortal': 'مورتال',
    'kombat': 'کامبت',
    'far': 'فار',
    'cry': 'کرای',
    'watch': 'واچ',
    'dogs': 'داگز',
    'legion': 'لژیون',
    'star': 'استار',
    'stellar': 'استلار',
    'jedi': 'جدای',
    'survivor': 'سوروایور',
    'fallen': 'فالن',
    'order': 'اردر',
    'outlaws': 'آوتلاوز',
    'battlefront': 'بتل‌فرانت',
    'battlefield': 'بتلفیلد',
    'final': 'فاینال',
    'fantasy': 'فانتزی',
    'tomb': 'تامب',
    'raider': 'ریدر',
    'rise': 'رایز',
    'dying': 'داینگ',
    'light': 'لایت',
    'beast': 'بیست',
    'silent': 'سایلنت',
    'hill': 'هیل',
    'townfall': 'تاون‌فال',
    'prince': 'پرنس',
    'persia': 'پرشیا',
    'lost': 'لاست',
    'crown': 'کراون',
    'ratchet': 'رچت',
    'clank': 'کلنک',
    'rift': 'ریفت',
    'apart': 'اپارت',
    'one': 'وان',
    'piece': 'پیس',
    'odyssey': 'ادیسه',
    'monster': 'مانستر',
    'hunter': 'هانتر',
    'wilds': 'وایلدز',
    'ea': 'ای‌ای',
    'sports': 'اسپورتس',
    'fc': 'اف‌سی',
    'game': 'گیم',
    'pass': 'پس',
    'death': 'دث',
    'stranding': 'استرندینگ',
    'plague': 'پلیگ',
    'tale': 'تیل',
    'legacy': 'لگاسی',
    'resonance': 'رزوننس',
    'hellblade': 'هل‌بلید',
    'saga': 'ساگا',
    "senua's": 'سه‌نوا',
    'senua': 'سه‌نوا',
    'borderlands': 'بوردرلندز',
    'cyberpunk': 'سایبرپانک',
    'elden': 'الدن',
    'ring': 'رینگ',
    'nightreign': 'نایترِین',
    'myth': 'میث',
    'wukong': 'ووکانگ',
    'like': 'لایک',
    'dragon': 'دراگون',
    'pirate': 'پایرت',
    'yakuza': 'یاکوزا',
    'hawaii': 'هاوایی',
    'street': 'استریت',
    'fighter': 'فایتر',
    'tekken': 'تکن',
    'tony': 'تونی',
    "hawk's": 'هاکس',
    'hawk': 'هاک',
    'pro': 'پرو',
    'skater': 'اسکیتر',
    'ghost': 'گست',
    'recon': 'ریکان',
    'breakpoint': 'بریک‌پوینت',
    'tom': 'تام',
    "clancy's": 'کلینسیز',
    'clancy': 'کلینسی',
    'cold': 'کلد',
    'cross': 'کراس',
    'gen': 'جن',
    'director': 'دایرکتور',
    "director's": 'دایرکتورز',
    'directors': 'دایرکتورز',
    'cut': 'کات',
    'year': 'ییر',
    'will': 'ویل',
    'wisps': 'ویسپس',
    'ori': 'اوری',
    'forbidden': 'فوربیدن',
    'west': 'وست',
    'horizon': 'هورایزن',
    'dark': 'دارک',
    'ages': 'ایجز',
    'age': 'ایج',
    'great': 'گریت',
    'circle': 'سرکل',
    'indiana': 'ایندینانا',
    'jones': 'جونز',
    'nitro': 'نیترو',
    'fueled': 'فیولد',
    'hot': 'هات',
    'pursuit': 'پرسوییت',
    'heat': 'هیت',
    'unbound': 'آنباند',
    'need': 'نید',
    'speed': 'اسپید',
    'palace': 'پلیس',
    'vault': 'والت',
    'classic': 'کلاسیک',
    'galactic': 'گالکتیک',
    'racers': 'ریسرز',
    'zero': 'زیرو',
    'company': 'کامپنی',
    'it': 'ایت',
    'takes': 'تیکس',
    'two': 'تو',
    'part': 'پارت',
    'back': 'بک',
    'blood': 'بلاد',
    'days': 'دیز',
    'gone': 'گان',
    'alan': 'الن',
    'wake': 'ویک',
    'batman': 'بتمن',
    'arkham': 'آرکام',
    'knight': 'نایت',
    'crash': 'کرش',
    'bandicoot': 'بندیکوت',
    'team': 'تیم',
    'racing': 'ریسینگ',
    'ctr': 'CTR',
    'crashiversary': 'کرشیورسری',
    'quadrilogy': 'کوآدریلوجی',
    'spyro': 'اسپایرو',
    'immortals': 'ایمور تالز',  # channel-style; not semantic «جاودانگان»
    'fenyx': 'فینیکس',
    'rising': 'رایزینگ',
    'aveum': 'آوئوم',
    'world': 'ورلد',
    'assassination': 'اسیسینیشن',
    'hitman': 'هیتمن',
    'hogwarts': 'هاگوارتز',
    'flight': 'فلایت',
    'simulator': 'سیمولاتور',
    'microsoft': 'مایکروسافت',
    'bannerlord': 'بنرلرد',
    'mount': 'ماونت',
    'blade': 'بلید',
    'path': 'پث',
    'exile': 'اگزایل',
    'kingdom': 'کینگدام',
    'come': 'کام',
    'deliverance': 'دلیورنس',
    'outer': 'آوتر',
    'worlds': 'ورلدز',
    'wild': 'وایلد',
    'hunt': 'هانت',
    'witcher': 'ویچر',
    'uncharted': 'انچارتد',
    'thieves': 'تیوز',
    'ninja': 'نینجا',
    'gaiden': 'گایدن',
    'yotei': 'یوتی',
    'yōtei': 'یوتی',
    'tsushima': 'تسوشیما',
    'heart': 'هارت',
    'chernobyl': 'چرنوبیل',
    'stalker': 'استاکر',
    'die': 'دای',
    'twice': 'توایس',
    'sekiro': 'سکیرو',
    'rebirth': 'ریبرث',
    'souls': 'سولز',
    'bleach': 'بلیچ',
    'art': 'آرت',
    'vengeance': 'ونجنس',
    'shinobi': 'شینوبی',
    'new': 'نیو',
    'dawn': 'دان',
    'hall': 'هال',
    'fame': 'فیم',
    'all': 'آل',
    'khaos': 'کی‌آس',
    'reigns': 'رینز',
    'last': 'لاست',
    'round': 'راند',
    'dead': 'دد',
    'alive': 'الایو',
    'daylight': 'دی‌لایت',
    'high': 'های',
    'life': 'لایف',
    'on': 'آن',
    'hi': 'های',
    'fi': 'فای',
    'rush': 'راش',
    'lies': 'لایز',
    'p': 'پی',
    'lords': 'لوردز',
    'random': 'رندوم',
    'empires': 'امپایرز',
    'total': 'توتال',
    'warhammer': 'وارهمر',
    'sid': 'سید',
    "meier's": 'مایرز',
    'meier': 'مایر',
    'civilization': 'سیویلایزیشن',
    'teenage': 'تینیج',
    'mutant': 'میوتنت',
    'turtles': 'تورتلز',
    'splintered': 'اسپلینترد',
    'fate': 'فیت',
    'what': 'وات',
    'remains': 'ریمینز',
    'edith': 'ادیث',
    'finch': 'فینچ',
    'casting': 'کستینگ',
    'frank': 'فرانک',
    'stone': 'استون',
    'police': 'پلیس',
    'patrol': 'پاترول',
    'officers': 'آفیسرز',
    'motogp': 'موتو جی‌پی',
    'top': 'تاپ',
    'spin': 'اسپین',
    'no': 'نو',
    'terminator': 'ترمیناتور',
    'ufc': 'UFC',
    'nba': 'NBA',
    'wwe': 'WWE',
    'f1': 'اف۱',
    'sega': 'ساگا',  # catalog typo for Saga
    'fc': 'اف‌سی',
    'gta': 'جی‌تی‌ای',
    'lego': 'لگو',
    'minecraft': 'ماین‌کرافت',
    'control': 'کنترل',
    'doom': 'دوم',
    'eternal': 'اترنال',
    'astro': 'آسترو',
    'bot': 'بات',
    'halo': 'هیلو',
    'infinite': 'اینفینیت',
    'forza': 'فورزا',
    'starfield': 'استارفیلد',
    'gears': 'گیرز',
    'sea': 'سی',
    'gran': 'گران',
    'turismo': 'توریسمو',
    'grand': 'گرند',
    'theft': 'تف',
    'auto': 'آتو',
    'red': 'رد',
    'redemption': 'ریدمپشن',
    'spider': 'اسپایدر',
    'man': 'من',
    'marvel': 'مارول',
    "marvel's": 'مارولز',
    'marvels': 'مارولز',
    'wolverine': 'ولورین',
    'ragnarok': 'رگناروک',
    'ragnarök': 'رگناروک',
    'sons': 'سانز',
    'sparta': 'اسپارت',
    'us': 'آس',
    'ii': '۲',
    'iii': '۳',
    'iv': '۴',
    'vi': '۶',
    'x': '۱۰',
    'xvi': '۱۶',
    's': 'اس',
    'k': 'کی',
    'overcooked': 'اورکوکد',
    'sifu': 'سیفو',
    'stray': 'استری',
    'hades': 'هیدز',
    'myst': 'میست',
    'indika': 'ایندیکا',
    'jusant': 'جوسانت',
    'nioh': 'نیو',
    'pragmata': 'پراگماتا',
    'saros': 'ساروس',
    'sworn': 'اسورن',
    'undisputed': 'آندیسپیوتد',
    'unravel': 'آنراول',
    'warlock': 'وارلاک',
    'wreckfest': 'رک‌فست',
    'painkiller': 'پین‌کیلر',
    'monopoly': 'مونوپولی',
    'out': 'آوت',
    'words': 'وردز',
    'blue': 'بلو',
    'reanimal': 'ری‌انیمال',
    'slitterhead': 'اسلیترهد',
    'sonic': 'سونیک',
    'superstars': 'سوپراستارز',
    'split': 'اسپلیت',
    'fiction': 'فیکشن',
    'crew': 'کرو',
    'motorfest': 'موتورفست',
    'foglands': 'فاگ‌لندز',
    'invincible': 'اینوینسیبل',
    'talos': 'تالوس',
    'principle': 'پرینسیپل',
    'homefront': 'هوم‌فرانت',
    'revolution': 'روولوشن',
    'injustice': 'اینجاستیس',
    'jagged': 'جگد',
    'alliance': 'الاینس',
    'gundam': 'گاندام',
    'evolution': 'اوولوشن',
    'halloween': 'هالووین',
    'campaign': 'کمپین',
    'evolved': 'اوولوود',
    'dune': 'دون',
    'awakening': 'اوکینینگ',
    'crimson': 'کریمسون',
    'desert': 'دزرت',
    'arc': 'آرک',
    'raiders': 'ریدرز',
    'ace': 'ایس',
    'combat': 'کامبت',
    'wings': 'وینگز',
    'theve': 'تیو',
    'beyond': 'بیاند',
    'hanwell': 'هنول',
    'bradley': 'بردلی',
    'badger': 'بجر',
    'family': 'فمیلی',
    'champions': 'چمپیونز',
    'kobe': 'کوبی',
    'bryant': 'برایانت',
    'sniper': 'اسنایپر',
    'elite': 'الایت',
    'sleeping': 'اسلیپینگ',
    'rayman': 'ریمن',
    'legends': 'لجندز',
    'retold': 'ریتولد',
    'shell': 'شل',
    'phantom': 'فانتوم',
    'pba': 'PBA',
    'bowling': 'بولینگ',
    'atv': 'ATV',
    'drift': 'دریفت',
    'tricks': 'تریکس',
    'avatar': 'آواتار',
    'frontiers': 'فرانتیرز',
    'pandora': 'پاندورا',
    'first': 'فرست',
    'until': 'آنتیل',
    'down': 'داون',
    'degrees': 'دیگریز',
    'separation': 'سپرِیشن',
    'diablo': 'دیابلو',
    'directive': 'دایرکتیو',
    'ghostrunner': 'گوسترانر',
    'metro': 'مترو',
    'mafia': 'مافیا',
    'darksiders': 'دارک‌سایدرز',
    'warmastered': 'وارمسترد',
    'overlord': 'اورلورد',
    'zone': 'زون',
    'forsakan': 'فورسکن',
    'hollows': 'هالوز',
    "demon's": 'دیمنز',
    'demons': 'دیمنز',
    'colossus': 'کولوسوس',
    'immortals': 'ایمور تالز',
}

_PHRASE_KEYS = sorted(_PHRASE_FA.keys(), key=len, reverse=True)


def has_persian_script(text: str | None) -> bool:
    return bool(_PERSIAN_RE.search(text or ''))


def _norm_key(title: str) -> str:
    s = unicodedata.normalize('NFKD', (title or '').strip().lower())
    s = ''.join(ch for ch in s if not unicodedata.combining(ch))
    # unify curly apostrophes then strip punctuation (keep spaces / hyphens)
    s = s.replace('’', "'").replace('‘', "'").replace('ʼ', "'")
    s = re.sub(r'[^\w\s&:\-+/!]', '', s, flags=re.UNICODE)
    return re.sub(r'\s+', ' ', s).strip()


# Re-key known map with normalized keys (apostrophes etc.)
_KNOWN_TITLE_FA = {_norm_key(k): v for k, v in list(_KNOWN_TITLE_FA.items())}


def known_title_fa(title: str) -> str:
    key = _norm_key(title)
    if not key:
        return ''
    if key in _KNOWN_TITLE_FA:
        return _KNOWN_TITLE_FA[key]
    for suffix in (
        ' deluxe edition',
        ' ultimate edition',
        ' standard edition',
        ' game of the year',
        ' goty',
        ' remastered',
        ' remake',
        ' definitive edition',
        ' gold edition',
        ' complete edition',
    ):
        if key.endswith(suffix):
            base = key[: -len(suffix)].strip()
            if base in _KNOWN_TITLE_FA:
                return _KNOWN_TITLE_FA[base]
    return ''


@dataclass(frozen=True)
class TitleFaResult:
    title_fa: str
    uncertain: bool
    unknown_tokens: tuple[str, ...]
    source: str  # known | dict | keep | empty


def _map_token(token: str) -> str | None:
    raw = token.strip()
    if not raw:
        return ''
    if raw.isdigit():
        return raw.translate(_DIGIT_FA)
    key = raw.lower().replace('’', "'").replace('‘', "'")
    if key in _WORD_FA:
        return _WORD_FA[key]
    # glued number like FC26 (after exact key miss)
    m = re.fullmatch(r"([A-Za-z']+)(\d+)", raw)
    if m:
        head = _map_token(m.group(1))
        if head is None:
            return None
        return head + m.group(2).translate(_DIGIT_FA)
    return None


def transliterate_title_fa(title: str) -> TitleFaResult:
    """
    Word/phrase dictionary transliteration.

    Returns empty ``title_fa`` with ``uncertain=True`` when any Latin word
    cannot be mapped confidently.
    """
    en = (title or '').strip()
    if not en:
        return TitleFaResult('', True, (), 'empty')
    if has_persian_script(en):
        return TitleFaResult(en[:255], False, (), 'keep')

    mapped = known_title_fa(en)
    if mapped:
        return TitleFaResult(mapped[:255], False, (), 'known')

    # Work on a punctuation-light copy for phrase replacement, then rebuild
    # with original separators via token scan.
    text = en.replace('’', "'").replace('‘', "'").replace('ʼ', "'")
    text = re.sub(r'\s+', ' ', text).strip()
    lower = text.lower()

    # Greedy phrase replace on a shadow string of word tokens.
    # Tokenize into words and separators.
    # Tokenize: keep letter+digit units (F1, FC26) together
    parts = re.split(r"([A-Za-z']+\d*|\d+)", text)
    # Rebuild lower words list for phrase matching indices
    words: list[str] = []
    word_idxs: list[int] = []  # index into parts
    for i, p in enumerate(parts):
        if re.fullmatch(r"[A-Za-z']+\d*|\d+", p or ''):
            words.append(p.lower().replace('’', "'"))
            word_idxs.append(i)

    used = [False] * len(words)
    out_words: list[str | None] = [None] * len(words)
    unknown: list[str] = []

    # Phrase match (longest first) over contiguous unused words
    joined = ' '.join(words)
    # Use index walk instead of string join for accuracy with punctuation gaps
    i = 0
    while i < len(words):
        if used[i]:
            i += 1
            continue
        matched = False
        for phrase in _PHRASE_KEYS:
            plist = phrase.split()
            n = len(plist)
            if i + n > len(words):
                continue
            window = words[i : i + n]
            # allow digits as-is in phrase? phrases are alpha
            if window == plist and not any(used[i : i + n]):
                fa = _PHRASE_FA[phrase]
                out_words[i] = fa
                for j in range(i + 1, i + n):
                    out_words[j] = ''  # consumed
                    used[j] = True
                used[i] = True
                i += n
                matched = True
                break
        if not matched:
            i += 1

    for wi, w in enumerate(words):
        if used[wi]:
            continue
        if w.isdigit():
            out_words[wi] = w.translate(_DIGIT_FA)
            used[wi] = True
            continue
        fa = _map_token(w)
        if fa is None:
            unknown.append(w)
            out_words[wi] = None
        else:
            out_words[wi] = fa
            used[wi] = True

    if unknown:
        return TitleFaResult('', True, tuple(dict.fromkeys(unknown)), 'empty')

    # Stitch back with original separators
    built: list[str] = []
    word_pos = 0
    for i, p in enumerate(parts):
        if re.fullmatch(r"[A-Za-z']+\d*|\d+", p or ''):
            piece = out_words[word_pos] or ''
            word_pos += 1
            if piece:
                built.append(piece)
        else:
            # keep punctuation/spacing; collapse leftover spaces around emptied words
            built.append(p or '')

    result = ''.join(built)
    result = re.sub(r'\s{2,}', ' ', result)
    result = re.sub(r'\s+([:,\-–—+/!])', r'\1', result)
    result = re.sub(r'([:\-–—+/])\s+', r'\1 ', result)
    result = result.strip(' -–—/')
    result = result.strip()
    if not result or not has_persian_script(result):
        return TitleFaResult('', True, tuple(dict.fromkeys(unknown)), 'empty')
    return TitleFaResult(result[:255], False, (), 'dict')


def phonetic_title_fa(title: str) -> str:
    """Deprecated — kept for import compatibility; always returns empty."""
    return ''


def resolve_title_fa(
    title: str,
    title_fa: str | None = None,
    *,
    translate: bool = False,  # ignored (Google disabled)
    keep_existing: bool = True,
) -> str:
    """
    Return a confident Persian display title, or ``''`` if uncertain.

    ``translate`` is accepted for backward compatibility but never calls Google.
    """
    del translate  # intentionally unused
    candidate = (title_fa or '').strip()
    if keep_existing and has_persian_script(candidate):
        # Reject obvious letter-phonetic garbage if English source looks clean
        # and candidate has weird doubled vowels from old phonetic — still keep
        # human/admin Persian as-is when keep_existing.
        return candidate[:255]

    result = transliterate_title_fa(title or '')
    return result.title_fa


def resolve_title_fa_detailed(
    title: str,
    title_fa: str | None = None,
    *,
    keep_existing: bool = True,
) -> TitleFaResult:
    candidate = (title_fa or '').strip()
    if keep_existing and has_persian_script(candidate):
        return TitleFaResult(candidate[:255], False, (), 'keep')
    return transliterate_title_fa(title or '')


def ensure_game_title_fa(
    game,
    *,
    force: bool = False,
    save: bool = True,
    translate: bool = False,
    clear_uncertain: bool = True,
) -> bool:
    """
    Fill ``game.title_fa`` from dictionary / known map.

    When uncertain and ``clear_uncertain``, sets empty string.
    Returns True if the model field was changed.
    """
    del translate
    current = (getattr(game, 'title_fa', None) or '').strip()
    if not force and has_persian_script(current):
        return False

    result = resolve_title_fa_detailed(
        getattr(game, 'title', '') or '',
        current if not force else '',
        keep_existing=not force,
    )
    new_val = result.title_fa
    if not new_val and clear_uncertain:
        new_val = ''

    if new_val == current:
        return False

    game.title_fa = new_val[:255] if new_val else ''
    if save:
        game.save(update_fields=['title_fa', 'updated_at'])
    return True


def backfill_missing_title_fa(
    *,
    limit: int = 0,
    force: bool = False,
    translate: bool = False,
    wipe: bool = False,
) -> dict:
    """Rebuild ``title_fa`` from dictionary. Returns stats + uncertain list."""
    del translate
    from apps.catalog.models import Game

    qs = Game.objects.all().order_by('id')
    if limit and limit > 0:
        qs = list(qs[:limit])
    else:
        qs = list(qs)

    scanned = 0
    updated = 0
    cleared = 0
    filled = 0
    uncertain: list[dict] = []

    for game in qs:
        scanned += 1
        if wipe:
            if game.title_fa:
                game.title_fa = ''
                game.save(update_fields=['title_fa', 'updated_at'])
                cleared += 1

        result = resolve_title_fa_detailed(game.title or '', '', keep_existing=False)
        new_val = result.title_fa or ''
        old = (game.title_fa or '').strip()
        if new_val != old:
            game.title_fa = new_val
            game.save(update_fields=['title_fa', 'updated_at'])
            updated += 1
        if new_val:
            filled += 1
        else:
            # Already-Persian English title field (PS Plus SKUs etc.)
            if has_persian_script(game.title or ''):
                if (game.title_fa or '') != (game.title or '')[:255]:
                    game.title_fa = (game.title or '')[:255]
                    game.save(update_fields=['title_fa', 'updated_at'])
                    updated += 1
                    filled += 1
            else:
                uncertain.append(
                    {
                        'id': game.id,
                        'title': game.title,
                        'unknown': list(result.unknown_tokens),
                    }
                )

    return {
        'scanned': scanned,
        'updated': updated,
        'cleared': cleared,
        'filled': filled,
        'uncertain_count': len(uncertain),
        'uncertain': uncertain,
    }
