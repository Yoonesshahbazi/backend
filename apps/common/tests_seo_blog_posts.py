from django.test import TestCase
from django.urls import reverse

from apps.common.models import BlogPost
from apps.common.seo_blog_posts import (
    AION2_LAUNCH_SLUG,
    BF6_RAPID_ROYALE_SLUG,
    DAWNWALKER_MILLION_SLUG,
    DUNE_SOLO_SLUG,
    FC27_BALANCE_UPDATE_SLUG,
    FC27_EARLY_ACCESS_SLUG,
    FC27_LITE_SLUG,
    FC27_REVIEWS_SLUG,
    FC27_GROUNDS_RESET_SLUG,
    FC27_UPDATE_SLUG,
    GTA6_LAUNCH_TRAILER_SLUG,
    GTA6_EDGE_PREVIEW_SLUG,
    GTA6_TV_AD_SLUG,
    GTA6_CODE_INBOX_SLUG,
    GTA6_PRELOAD_LIVE_SLUG,
    GTA6_PRELOAD_TRAILER_SLUG,
    GTA6_PRESALES_SLUG,
    GTA6_LEONIDA_MAP_SLUG,
    GTA6_KOREA_RATING_SLUG,
    GTA6_PTO_SURVEY_SLUG,
    GTA6_KURTAJ_PLEA_SLUG,
    GTA6_METASCORE_SLUG,
    GTA6_WEEKEND_SALES_SLUG,
    GTA6_PS_LAUNCH_SLUG,
    GTA6_PATCH_SLUG,
    GTA6_XBOX_LEAK_SLUG,
    GTA6_WEEK1_SALES_SLUG,
    GTA6_PC_FAKE_60FPS_SLUG,
    GTA6_USER_SCORE_SLUG,
    GTA6_PATCH3_SLUG,
    GTA6_ONLINE_2027_SLUG,
    GTA6_IRAQ_BAN_SLUG,
    MW4_ITAEWON_SLUG,
    MW4_LAUNCH_SLUG,
    MW4_POSSESSION_UPDATE_SLUG,
    GTA6_LOVE_MAGAZINE_SLUG,
    GTA6_PC_STREAM_SLUG,
    GTA6_PRELOAD_PRICE_SLUG,
    GTA6_SLEEP_WEIGHT_SLUG,
    GTA6_HEAT_SLUG,
    GTA6_ALBUM_SLUG,
    GTA6_MIAMI_SIGN_SLUG,
    GTA6_POSTER_SLUG,
    GTA6_UNLOCK_TIMES_SLUG,
    GTA6_WEAPONS_NPC_SLUG,
    ORIGINAL_SOURCE_PREFIX,
    SEO_CAMPAIGN_SLUGS,
    SEO_GUIDE_PRIORITY_SLUGS,
    SEO_PILLAR_POSTS,
    SEO_UNPUBLISH_SLUGS,
    ensure_seo_blog_posts,
    is_original_source_url,
)


class SeoBlogPostsTests(TestCase):
    def test_is_original_source_url(self):
        self.assertTrue(
            is_original_source_url(f'{ORIGINAL_SOURCE_PREFIX}checklist')
        )
        self.assertFalse(is_original_source_url('https://zoomg.ir/a'))

    def test_ensure_upserts_and_publishes(self):
        # Pre-create a satellite that must be unpublished on ensure.
        BlogPost.objects.create(
            slug=SEO_UNPUBLISH_SLUGS[0],
            source_url=f'{ORIGINAL_SOURCE_PREFIX}{SEO_UNPUBLISH_SLUGS[0]}',
            title_fa='قدیمی',
            excerpt_fa='x',
            body_fa='y',
            is_published=True,
        )
        stats = ensure_seo_blog_posts()
        self.assertEqual(stats['created'], len(SEO_PILLAR_POSTS))
        self.assertGreaterEqual(stats['unpublished'], 1)
        self.assertEqual(
            BlogPost.objects.filter(
                source_url__startswith=ORIGINAL_SOURCE_PREFIX,
                is_published=True,
            ).count(),
            len(SEO_PILLAR_POSTS),
        )
        self.assertFalse(
            BlogPost.objects.get(
                source_url=f'{ORIGINAL_SOURCE_PREFIX}{SEO_UNPUBLISH_SLUGS[0]}'
            ).is_published
        )
        again = ensure_seo_blog_posts()
        self.assertEqual(again['created'], 0)
        self.assertEqual(again['updated'], len(SEO_PILLAR_POSTS))

    def test_ensure_skips_admin_edited_pillar(self):
        ensure_seo_blog_posts()
        slug = SEO_PILLAR_POSTS[0]['slug']
        post = BlogPost.objects.get(slug=slug)
        post.title_fa = 'ویرایش دستی ادمین'
        post.body_fa = '<p>متن ادمین که نباید seed عوض کند.</p>'
        post.cover_image = '/media/blog/admin-cover.webp'
        post.admin_edited = True
        post.save(
            update_fields=['title_fa', 'body_fa', 'cover_image', 'admin_edited', 'updated_at']
        )
        ensure_seo_blog_posts()
        post.refresh_from_db()
        self.assertEqual(post.title_fa, 'ویرایش دستی ادمین')
        self.assertIn('متن ادمین', post.body_fa)
        self.assertEqual(post.cover_image, '/media/blog/admin-cover.webp')

    def test_blog_list_hides_campaign_keeps_detail(self):
        ensure_seo_blog_posts()
        campaign_slug = next(iter(SEO_CAMPAIGN_SLUGS))
        list_res = self.client.get(reverse('blog-list'))
        self.assertEqual(list_res.status_code, 200)
        payload = list_res.json()
        rows = payload.get('results', payload) if isinstance(payload, dict) else payload
        self.assertNotIn(campaign_slug, [row['slug'] for row in rows])
        detail = self.client.get(reverse('blog-detail', kwargs={'slug': campaign_slug}))
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()['slug'], campaign_slug)

    def test_gta_campaign_reads_like_a_gamer_article(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn('اگه می‌خوای', post.body_fa)
        self.assertIn('مسیر خرید قانونی جی‌تی‌ای ۶ در ایران', post.body_fa)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('از تریلرها چی فهمیدیم؟', post.body_fa)
        self.assertNotIn('این مقالهٔ کمپین', post.body_fa)
        self.assertNotIn('مسیر شفاف', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('gta6-collage', post.body_fa)
        self.assertIn('۷۹.۹۹', post.body_fa)
        self.assertIn('۹۹.۹۹', post.body_fa)
        self.assertIn('نسخه PC همزمان نمی‌آید', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('Vintage Vice City Pack', post.body_fa)
        summary_at = post.body_fa.index('خلاصهٔ ماجرا')
        art_at = post.body_fa.index('gta6-collage')
        faq_at = post.body_fa.index('سوالات پرتکرار')
        self.assertLess(summary_at, art_at)
        self.assertLess(art_at, faq_at)

    def test_hot_game_pillars_have_faq_cta_and_depth(self):
        ensure_seo_blog_posts()
        required = {
            'gheymat-account-fc-27': 'ps-ea-fc-27',
            'gheymat-account-black-ops-7': 'ps-call-of-duty-black-ops-7',
            'gheymat-account-battlefield-6': 'ps-battlefield-6',
            'gheymat-account-ghost-of-yotei': 'ps-ghost-of-yotei',
            'gheymat-account-resident-evil-requiem': 'ps-resident-evil-requiem',
            'gheymat-account-ac-shadows': 'ps-ac-shadows',
            'gheymat-account-mortal-kombat-1': 'ps-mortal-kombat-1',
        }
        for slug, game_id in required.items():
            post = BlogPost.objects.get(slug=slug)
            self.assertIn('blog-faq', post.body_fa, slug)
            self.assertIn('blog-faq-item', post.body_fa, slug)
            self.assertIn(f'/game/{game_id}', post.body_fa, slug)
            self.assertIn('blog-cta-link', post.body_fa, slug)
            self.assertIn('اشتباهات رایج', post.body_fa, slug)
            self.assertIn('/guides/legal-ps-accounts', post.body_fa, slug)
            self.assertIn('/guides/ps-account-capacities', post.body_fa, slug)
        fc = BlogPost.objects.get(slug='gheymat-account-fc-27')
        self.assertIn('فیفا ۲۷', fc.title_fa)
        self.assertIn('فیفا ۲۷', fc.body_fa)
        self.assertIn('/guides/fc-27', fc.body_fa)
        self.assertIn('/game/ps-ea-fc-27', fc.body_fa)
        self.assertEqual(
            list(SEO_GUIDE_PRIORITY_SLUGS[:3]),
            [
                'khabar-gta-6-gameplay-netflix',
                'khabar-gta-6-netflix-pasfarda',
                'gheymat-account-fc-27',
            ],
        )
        # Hashed media covers (bare .webp filenames 404 on the API media store).
        yotei = BlogPost.objects.get(slug='gheymat-account-ghost-of-yotei')
        mk1 = BlogPost.objects.get(slug='gheymat-account-mortal-kombat-1')
        self.assertIn('0b66c74dec', yotei.cover_image)
        self.assertIn('7df72f05ac', mk1.cover_image)

    def test_battlefield_story_pillar_has_scene_and_visuals(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='gheymat-account-battlefield-6')
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-pull', post.body_fa)
        self.assertIn('blog-story-frame', post.body_fa)
        self.assertIn('blog-story-split', post.body_fa)
        self.assertIn('داره لود می‌کنه', post.body_fa)
        self.assertIn('/covers/ps-battlefield-6-v2.jpg', post.body_fa)
        self.assertIn('/game/ps-battlefield-6', post.body_fa)
        self.assertIn('خود بازی چه داستانی دارد', post.body_fa)
        self.assertIn('blog-story-beats', post.body_fa)
        self.assertIn('Pax Armata', post.body_fa)
        self.assertIn('Dagger 1-3', post.body_fa)
        self.assertIn('ناتو', post.body_fa)
        self.assertIn('اسپویل', post.body_fa)
        self.assertNotIn('Melissa Mills', post.body_fa)
        self.assertNotIn('Kincaid', post.body_fa)
        self.assertNotIn('Kotaku', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        lore_at = post.body_fa.index('خود بازی چه داستانی دارد')
        capacity_at = post.body_fa.index('دو راه، یک جمعه')
        self.assertLess(lore_at, capacity_at)

    def test_gta6_army_leave_story_has_seo_links_and_sources(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='khabar-gta-6-merkhasi-artesh-amerika')
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-beats', post.body_fa)
        self.assertIn('gta6-army-memo', post.body_fa)
        self.assertIn('blog-media/gta6-army-esports', post.cover_image)
        self.assertIn('9th Brigade Engineer Battalion', post.body_fa)
        self.assertIn('Fort Stewart', post.body_fa)
        self.assertIn('taskandpurpose.com', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/blog/gheymat-account-gta-6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('شبکه معرفی مشتری به فروشگاه‌ها و مراکز نصب بازی', post.body_fa)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertIn('جی‌تی‌ای ۶', post.title_fa)
        self.assertNotIn('viral', post.title_fa)
        self.assertNotIn('viral', post.body_fa)
        self.assertNotIn('hype', post.body_fa.lower())
        self.assertNotIn('enlisted', post.body_fa.lower())
        self.assertNotIn('re-enlist', post.body_fa.lower())
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn('/blog/khabar-gta-6-merkhasi-artesh-amerika', campaign.body_fa)
        self.assertIn('/blog/khabar-gta-6-cyberleek-lik-rockstar', campaign.body_fa)
        self.assertIn('/blog/khabar-gta-6-gameplay-netflix', campaign.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-pasfarda', campaign.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-saat-iran', campaign.body_fa)
        self.assertIn('/blog/khabar-gta-6-faaliat-janebi', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_SLEEP_WEIGHT_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_WEAPONS_NPC_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_UNLOCK_TIMES_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_HEAT_SLUG}', campaign.body_fa)
        self.assertNotIn('/blog/khabar-gta-6-cyberleek-lik-rakstar', campaign.body_fa)

    def test_gta6_gameplay_netflix_breakdown_has_systems_and_links(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='khabar-gta-6-gameplay-netflix')
        self.assertEqual(post.title_fa, 'نقد و بررسی جی‌تی‌ای ۶؛ گیم‌پلی رسمی GTA 6')
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('نقد و بررسی جی‌تی‌ای ۶', post.excerpt_fa)
        self.assertIn('نقد و بررسی جی‌تی‌ای ۶ از کجا بخوانم', post.body_fa)
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('دو قهرمان به‌عنوان یک واحد', post.body_fa)
        self.assertIn('تعامل با دنیا', post.body_fa)
        self.assertIn('پلیس و سیستم Wanted', post.body_fa)
        self.assertIn('دزدی ماشین', post.body_fa)
        self.assertIn('مبارزه و سیستم Focus', post.body_fa)
        self.assertIn('Criminal Profile', post.body_fa)
        self.assertIn('فعالیت‌های فرعی', post.body_fa)
        self.assertIn('داستان و جهان داخل فوتیج', post.body_fa)
        self.assertIn('Waink', post.body_fa)
        self.assertIn('Boobie Ike', post.body_fa)
        self.assertIn('Brian Heder', post.body_fa)
        self.assertIn('Raul', post.body_fa)
        self.assertIn('Andres de Leon', post.body_fa)
        self.assertIn('۲۶ دقیقه', post.body_fa)
        self.assertIn('PS5', post.body_fa)
        self.assertIn('۱۹ نوامبر', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-pasfarda', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-saat-iran', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-faaliat-janebi', post.body_fa)
        self.assertIn('راب نلسون', post.body_fa)
        self.assertIn('IGN', post.body_fa)
        self.assertIn('gta6-netflix-cover', post.cover_image)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertTrue(post.is_indexable)
        self.assertNotIn('سایبرلیک', post.title_fa)
        self.assertNotIn('سایبرلیک', post.excerpt_fa)
        self.assertNotIn('سایبرلیک', post.body_fa)
        self.assertNotIn('cyberleek', post.body_fa.lower())
        self.assertNotIn('کلیپ لیک', post.body_fa)
        self.assertNotIn('فایل لیک', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        pasfarda = BlogPost.objects.get(slug='khabar-gta-6-netflix-pasfarda')
        saat = BlogPost.objects.get(slug='khabar-gta-6-netflix-saat-iran')
        self.assertIn('/blog/khabar-gta-6-gameplay-netflix', pasfarda.body_fa)
        self.assertIn('/blog/khabar-gta-6-gameplay-netflix', saat.body_fa)

    def test_gta6_netflix_pasfarda_is_the_live_countdown_story(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='khabar-gta-6-netflix-pasfarda')
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('۲۲:۳۰', post.body_fa)
        self.assertIn('۴:۳۰', post.body_fa)
        self.assertIn('۲۷ اوت', post.body_fa)
        self.assertIn('لیک کنسلش نکرد', post.title_fa)
        self.assertIn('gta6-netflix-cover', post.cover_image)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-cyberleek-lik-rockstar', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-saat-iran', post.body_fa)
        self.assertIn('۲۶ دقیقه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertTrue(post.is_indexable)
        self.assertNotIn('۲۳:۳۰', post.body_fa)
        self.assertNotIn('/blog/gta-6-netflix-extended-look-27-mordad', post.body_fa)

    def test_hot_pillars_mention_august_2026_facts(self):
        ensure_seo_blog_posts()
        fc = BlogPost.objects.get(slug='gheymat-account-fc-27')
        self.assertIn('۲۵ سپتامبر ۲۰۲۶', fc.body_fa)
        self.assertIn('آگوئرو', fc.body_fa)
        bo7 = BlogPost.objects.get(slug='gheymat-account-black-ops-7')
        self.assertIn('Rex Infernus', bo7.body_fa)
        bf6 = BlogPost.objects.get(slug='gheymat-account-battlefield-6')
        self.assertIn('Wake Island', bf6.body_fa)
        yotei = BlogPost.objects.get(slug='gheymat-account-ghost-of-yotei')
        self.assertIn('Echoes of Sekigahara', yotei.body_fa)
        requiem = BlogPost.objects.get(slug='gheymat-account-resident-evil-requiem')
        self.assertIn('صدر جدول فروش انگلیس', requiem.body_fa)
        shadows = BlogPost.objects.get(slug='gheymat-account-ac-shadows')
        self.assertIn('Black Flag Resynced', shadows.body_fa)

    def test_gta6_cyberleek_story_has_voice_seo_and_cover(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='khabar-gta-6-cyberleek-lik-rockstar')
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('blog-story-beats', post.body_fa)
        self.assertIn('سایبرلیک', post.title_fa)
        self.assertIn('GTA 6', post.title_fa)
        self.assertIn('gta6-cyberleek-cover', post.cover_image)
        self.assertIn('/blog-media/gta6-cyberleek-banner.jpg', post.body_fa)
        self.assertNotIn('/blog-media/gta6-cyberleek-cover.jpg', post.body_fa)
        self.assertIn('پازل', post.body_fa)
        self.assertIn('تصاویر لیک‌شده', post.body_fa)
        self.assertIn('من تست کردم و نشون نداد', post.body_fa)
        self.assertNotIn('رأی جمعی', post.body_fa)
        self.assertIn('Take-Two', post.body_fa)
        self.assertIn('مایکروسافت', post.body_fa)
        self.assertIn('دیسکورد', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/blog/gheymat-account-gta-6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertTrue(post.is_indexable)
        self.assertNotIn('stolen content', post.body_fa.lower())
        self.assertNotIn('viral', post.body_fa.lower())
        self.assertIn('/blog/khabar-gta-6-netflix-pasfarda', post.body_fa)
        self.assertNotIn('/blog/gta-6-netflix-extended-look-27-mordad', post.body_fa)

    def test_crawled_lucia_story_is_adopted_and_rewritten_clearly(self):
        slug = 'gta-6-cyberleek-d135a052'
        crawled = BlogPost.objects.create(
            slug=slug,
            source_url='https://www.gamesradar.com/old-machine-translation/',
            title_fa='فاش شدن جدید GTA 6 نشان می دهد',
            excerpt_fa='ترجمه قدیمی',
            body_fa='متن نامفهوم',
            is_published=True,
        )

        ensure_seo_blog_posts()

        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.source_url, f'{ORIGINAL_SOURCE_PREFIX}{slug}')
        self.assertEqual(post.title_fa, 'لیک جدید GTA 6 درباره لوسیا واقعاً چی می‌گه؟')
        self.assertIn('Return to Lucia', post.body_fa)
        self.assertIn('چه چیزی هنوز ثابت نشده؟', post.body_fa)
        self.assertIn('دسترسی به نسخه کامل GTA 6 هنوز فقط یک ادعاست', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn(
            'gta6-cyberleek-lucia-page-cover-c27caa165e.webp',
            post.cover_image,
        )
        self.assertNotIn('gta6-cyberleek-lucia-cover-48dc20e3e0.webp', post.body_fa)
        for image in (
            'gta6-cyberleek-nail-salon-5075c67ea1.webp',
            'gta6-cyberleek-lucia-prison-42d09702e2.webp',
            'gta6-cyberleek-lucia-gym-1f848d19ef.webp',
        ):
            self.assertIn(f'/media/blog/{image}', post.body_fa)
        self.assertNotIn(
            'gta6-cyberleek-lucia-portrait-18258ad98d.webp',
            post.body_fa,
        )
        self.assertEqual(BlogPost.objects.filter(slug=slug).count(), 1)

    def test_crawled_night_chase_leak_is_adopted_and_rewritten(self):
        old_slug = 'gta-6-60b32619'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url='https://www.gamesradar.com/old-machine-translation/',
            title_fa='درز جدید GTA 6 برای تعقیب و گریز پلیسی بی‌نظم شبانه',
            excerpt_fa='ترجمه ماشینی ناقص',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند. صحنه پس از اعتبارسنجی MCU.</p>',
            is_published=True,
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, 'khabar-gta-6-lucia-katesin')
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-lucia-katesin',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(post.title_fa, 'لیک شبانه GTA 6؛ تعقیب پلیس و کات‌سین Lucia')
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('Cyberleek', post.body_fa)
        self.assertIn('Lucia', post.body_fa)
        self.assertIn('۱۹ نوامبر', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-cyberleek-lik-rockstar', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-pasfarda', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('لینک فایل لیک این‌جا نمی‌ذاریم', post.body_fa)
        self.assertNotIn('اعتبارسنجی', post.body_fa)
        self.assertNotIn('MCU', post.body_fa)
        self.assertNotIn('The Last of Us', post.body_fa)
        self.assertNotIn('Naughty Dog', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-taaviz-lucia-jason', post.body_fa)
        self.assertEqual(BlogPost.objects.filter(slug='khabar-gta-6-lucia-katesin').count(), 1)

    def test_crawled_protagonist_switch_is_adopted_and_rewritten(self):
        old_slug = 'gta-6-d327e1b8'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url='https://www.gamespot.com/articles/how-switching-between-gta-6s-two-protagonists-works/',
            title_fa='نحوه جابجایی بین دو شخصیت اصلی GTA 6',
            excerpt_fa='علیرغم نشت‌های «دلخراش» الان Rockstar Games را رنج می‌دهد',
            body_fa='<p>علیرغم نشت‌های «دلخراش». غوطه ور شوند. در این خبر کاربران می‌توانند مشاهده کنند.</p>',
            is_published=True,
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, 'khabar-gta-6-taaviz-lucia-jason')
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-taaviz-lucia-jason',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(
            post.title_fa,
            'تعویض Lucia و Jason وسط تعقیب GTA 6 چطوره؟',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('گیم‌اسپات', post.body_fa)
        self.assertIn('گیم‌اسپات', post.excerpt_fa)
        self.assertNotIn('GameSpot', post.body_fa)
        self.assertNotIn('GameSpot', post.excerpt_fa)
        self.assertIn('Dazed', post.body_fa)
        self.assertIn('Lucia', post.body_fa)
        self.assertIn('Jason', post.body_fa)
        self.assertIn('۱۹ نوامبر', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('انتشار جی‌تی‌ای ۶', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('لئوندیا', post.body_fa)
        self.assertNotIn('Leonida', post.body_fa)
        self.assertNotIn('لیک‌ها جدا هستند', post.body_fa)
        self.assertIn('این مصاحبه است، لیک نیست', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-lucia-katesin', post.body_fa)
        self.assertIn('gta-6-lucia-jason-bar', post.cover_image)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('لینک فایل لیک این‌جا نمی‌ذاریم', post.body_fa)
        self.assertNotIn('دلخراش', post.body_fa)
        self.assertNotIn('غوطه ور', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertEqual(
            BlogPost.objects.filter(slug='khabar-gta-6-taaviz-lucia-jason').count(),
            1,
        )

    def test_crawled_side_activities_is_adopted_and_rewritten(self):
        old_slug = 'gta-6-eb6d75c5'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url='https://www.gamesradar.com/games/grand-theft-auto/gta-6-side-activities/',
            title_fa='تمامی فعالیت های جانبی GTA 6 تاکنون تایید شده است',
            excerpt_fa='ترجمه ماشینی ناقص',
            body_fa='<p>(اعتبار تصویر: Rockstar) ورزش های آبی اسکوتر سواری.</p>',
            is_published=True,
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, 'khabar-gta-6-faaliat-janebi')
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-faaliat-janebi',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(
            post.title_fa,
            'فعالیت‌های جانبی GTA 6 که نگاه تمدیدشده نشون داد',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('gta6-side-parachute', post.cover_image)
        self.assertIn('gta6-side-basejump', post.body_fa)
        self.assertIn('gta6-side-airboat', post.body_fa)
        self.assertIn('gta6-side-scooter', post.body_fa)
        self.assertIn('Lucia از برج می‌پره', post.body_fa)
        self.assertIn('گیمزرادار', post.body_fa)
        self.assertIn('۳ علیه ۳', post.body_fa)
        self.assertIn('حدس', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-gameplay-netflix', post.body_fa)
        self.assertIn('نقد و بررسی جی‌تی‌ای ۶', post.body_fa)
        self.assertIn('خوشه اصلی جی‌تی‌ای ۶', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('لینک فایل لیک نمی‌گذاریم', post.body_fa)
        self.assertNotIn('اعتبار تصویر: Rockstar', post.body_fa)
        self.assertNotIn('(اعتبار تصویر', post.body_fa)
        self.assertNotIn('Image credit', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('تاکنون تایید شده', post.title_fa)
        self.assertEqual(
            BlogPost.objects.filter(slug='khabar-gta-6-faaliat-janebi').count(),
            1,
        )

    def test_crawled_netflix_watch_guide_is_adopted_and_rewritten(self):
        old_slug = 'gta-6-8ad08b98'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url='https://www.gamesradar.com/how-to-watch-the-gta-6-extended-look-netflix/',
            title_fa='چگونه ظاهر توسعه یافته GTA 6 را تماشا کنیم',
            excerpt_fa='۶ بعد از ظهر PT، ۹ بعد از ظهر به وقت شرقی',
            body_fa=(
                '<p>۶ بعد از ظهر PT، ۹ بعد از ظهر به وقت شرقی، '
                '۲ بامداد BST، ۳ بامداد CEST. ظاهر توسعه یافته را مشاهده کنید.</p>'
            ),
            is_published=True,
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, 'khabar-gta-6-netflix-saat-iran')
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-netflix-saat-iran',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(
            post.title_fa,
            'نگاه تمدیدشده GTA 6؛ یوتیوب ۴:۳۰ بامداد ایران',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('۴:۳۰', post.body_fa)
        self.assertIn('۲۲:۳۰', post.body_fa)
        self.assertIn('۲۶ دقیقه', post.body_fa)
        self.assertIn('نگاه تمدیدشده', post.body_fa)
        self.assertIn('/blog/khabar-gta-6-netflix-pasfarda', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('gta6-netflix-live-breakdown', post.cover_image)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('ظاهر توسعه یافته', post.body_fa)
        self.assertNotIn('ظاهر توسعه یافته', post.title_fa)
        self.assertNotIn(' BST', post.body_fa)
        self.assertNotIn('CEST', post.body_fa)
        self.assertNotIn('بعد از ظهر PT', post.body_fa)
        self.assertNotIn('به وقت شرقی', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertEqual(
            BlogPost.objects.filter(slug='khabar-gta-6-netflix-saat-iran').count(),
            1,
        )

    def test_cyberleek_slug_renames_rakstar_typo(self):
        old = BlogPost.objects.create(
            slug='khabar-gta-6-cyberleek-lik-rakstar',
            source_url=f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-cyberleek-lik-rakstar',
            title_fa='قدیمی',
            excerpt_fa='x',
            body_fa='y',
            is_published=True,
        )
        published_at = old.published_at
        ensure_seo_blog_posts()
        self.assertFalse(
            BlogPost.objects.filter(slug='khabar-gta-6-cyberleek-lik-rakstar').exists()
        )
        post = BlogPost.objects.get(slug='khabar-gta-6-cyberleek-lik-rockstar')
        self.assertEqual(post.pk, old.pk)
        self.assertTrue(post.is_published)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-gta-6-cyberleek-lik-rockstar',
        )
        if published_at:
            self.assertEqual(post.published_at, published_at)

    def test_gta6_netflix_canonical_is_pasfarda_and_old_slug_unpublishes(self):
        BlogPost.objects.create(
            slug='gta-6-netflix-extended-look-27-mordad',
            source_url=f'{ORIGINAL_SOURCE_PREFIX}gta-6-netflix-extended-look-27-mordad',
            title_fa='قدیمی نت‌فلیکس',
            excerpt_fa='x',
            body_fa='y',
            is_published=True,
            is_indexable=True,
        )
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='khabar-gta-6-netflix-pasfarda')
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('نت‌فلیکس', post.body_fa)
        self.assertIn('۲۲:۳۰', post.body_fa)
        self.assertIn('۷۹.۹۹', BlogPost.objects.get(slug='gheymat-account-gta-6').body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('gta6-netflix-cover', post.cover_image)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        old = BlogPost.objects.get(
            source_url=f'{ORIGINAL_SOURCE_PREFIX}gta-6-netflix-extended-look-27-mordad'
        )
        self.assertFalse(old.is_published)

    def test_home_teaser_leads_with_latest_original_news(self):
        from datetime import timedelta

        from django.utils import timezone

        ensure_seo_blog_posts()
        BlogPost.objects.filter(
            source_url__startswith=ORIGINAL_SOURCE_PREFIX
        ).update(published_at=timezone.now() - timedelta(days=40))
        recent = BlogPost.objects.get(slug=AION2_LAUNCH_SLUG)
        recent.published_at = timezone.now()
        recent.save(update_fields=['published_at'])
        BlogPost.objects.create(
            slug='news-weeks-ago',
            source_url='https://example.com/news-old',
            title_fa='خبر چند هفته پیش',
            excerpt_fa='قدیمی',
            body_fa='بدنه',
            is_published=True,
            related_game_id='ps-astro',
            published_at=timezone.now() - timedelta(days=21),
        )
        res = self.client.get(reverse('blog-home'))
        self.assertEqual(res.status_code, 200)
        slugs = [row['slug'] for row in res.json()]
        self.assertEqual(slugs[0], AION2_LAUNCH_SLUG)
        self.assertLess(slugs.index(AION2_LAUNCH_SLUG), slugs.index('news-weeks-ago'))
        self.assertNotIn('gheymat-account-gta-6', slugs)
        self.assertLessEqual(len(slugs), 4)

    def test_missing_seo_slug_seeds_on_detail(self):
        slug = 'khabar-gta-6-gameplay-netflix'
        self.assertFalse(BlogPost.objects.filter(slug=slug).exists())
        res = self.client.get(reverse('blog-detail', kwargs={'slug': slug}))
        self.assertEqual(res.status_code, 200)
        payload = res.json()
        self.assertEqual(payload['slug'], slug)
        title = payload.get('titleFa') or payload.get('title_fa') or ''
        self.assertEqual(title, 'نقد و بررسی جی‌تی‌ای ۶؛ گیم‌پلی رسمی GTA 6')
        self.assertTrue(BlogPost.objects.filter(slug=slug, is_published=True).exists())

    def test_dawnwalker_gamer_review_has_shots_voice_and_cta(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug='barrasi-the-blood-of-dawnwalker')
        self.assertEqual(post.title_fa, 'The Blood of Dawnwalker؛ روز انسان، شب خون')
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertEqual(post.related_game_id, 'ps-the-blood-of-dawnwalker')
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertIn('blog-story', post.body_fa)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('blog-story-frame', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-town.webp', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-combat.webp', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-night.webp', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-coen.webp', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-nightform.webp', post.body_fa)
        self.assertIn('/blog-media/dawnwalker-court.webp', post.body_fa)
        self.assertIn('dawnwalker-town.webp', post.cover_image)
        self.assertIn('/game/ps-the-blood-of-dawnwalker', post.body_fa)
        self.assertIn('blog-cta-link', post.body_fa)
        self.assertIn('/blog/khabar-dawnwalker-boss-dadgah', post.body_fa)
        self.assertIn('/blog/khabar-dawnwalker-infamy-ahkam', post.body_fa)
        self.assertIn('Coen', post.body_fa)
        self.assertIn('Rebel Wolves', post.body_fa)
        self.assertIn('OpenCritic', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertNotIn('Xanthe', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('شایان ذکر', post.body_fa)
        self.assertNotIn('مورد بررسی قرار گرفت', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertIn('عدد تومان ثابت نمی‌نویسم', post.body_fa)

    def test_dawnwalker_hashed_news_renames_to_stable_hub_slugs(self):
        bosses = BlogPost.objects.create(
            slug='blood-of-dawnwalker-b22709b3',
            source_url='https://www.gamespot.com/articles/blood-of-dawnwalker-boss-guide/',
            title_fa='قدیمی باس',
            excerpt_fa='x',
            body_fa='<p><a href="/blog/post-54387ff1">infamy</a></p>',
            is_published=True,
            is_indexable=True,
            related_game_id='ps-the-blood-of-dawnwalker',
            admin_edited=True,
        )
        infamy = BlogPost.objects.create(
            slug='post-54387ff1',
            source_url='https://www.gamespot.com/articles/blood-of-dawnwalker-edicts/',
            title_fa='قدیمی infamy',
            excerpt_fa='x',
            body_fa='<p><a href="/blog/blood-of-dawnwalker-b22709b3">boss</a></p>',
            is_published=True,
            is_indexable=True,
            related_game_id='ps-the-blood-of-dawnwalker',
            admin_edited=True,
        )
        ensure_seo_blog_posts()
        bosses.refresh_from_db()
        infamy.refresh_from_db()
        self.assertEqual(bosses.slug, 'khabar-dawnwalker-boss-dadgah')
        self.assertEqual(infamy.slug, 'khabar-dawnwalker-infamy-ahkam')
        self.assertEqual(
            bosses.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}khabar-dawnwalker-boss-dadgah',
        )
        self.assertFalse(bosses.admin_edited)
        self.assertFalse(
            BlogPost.objects.filter(slug='blood-of-dawnwalker-b22709b3').exists()
        )
        self.assertFalse(BlogPost.objects.filter(slug='post-54387ff1').exists())
        self.assertIn('/game/ps-the-blood-of-dawnwalker', bosses.body_fa)
        self.assertIn('/blog/khabar-dawnwalker-infamy-ahkam', bosses.body_fa)
        self.assertIn('/blog/barrasi-the-blood-of-dawnwalker', bosses.body_fa)
        self.assertIn('/game/ps-the-blood-of-dawnwalker', infamy.body_fa)
        self.assertIn('/blog/khabar-dawnwalker-boss-dadgah', infamy.body_fa)
        self.assertNotIn('/blog/post-54387ff1', bosses.body_fa)
        self.assertNotIn('/blog/blood-of-dawnwalker-b22709b3', infamy.body_fa)

    def test_crawled_gta6_sleep_weight_is_adopted_and_rewritten(self):
        old_slug = 'gta-6-7e8a7ed8'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url=(
                'https://www.gamesradar.com/games/grand-theft-auto/'
                'gta-6-is-a-bit-too-real-for-me-rockstar-will-punish-you-'
                'if-jason-and-lucia-dont-get-a-good-nights-sleep-we-track-lots-of-things/'
            ),
            title_fa='GTA 6 برای من کمی واقعی است - اگر جیسون و لوسیا خوب',
            excerpt_fa='ترجمه ماشینی ناقص سلامت و خواب',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند. سوخت خودرو و وزن.</p>',
            is_published=True,
            related_game_id='ps-gta6',
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, GTA6_SLEEP_WEIGHT_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_SLEEP_WEIGHT_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(post.title_fa, 'GTA 6 واقعی می‌شه؛ خواب و وزن لوسیا و جیسون')
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('Rob Nelson', post.body_fa)
        self.assertIn('Lucia', post.body_fa)
        self.assertIn('Jason', post.body_fa)
        self.assertIn('TGG', post.body_fa)
        self.assertIn('gamesradar.com', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        res = self.client.get(
            reverse('blog-detail', kwargs={'slug': GTA6_SLEEP_WEIGHT_SLUG})
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_SLEEP_WEIGHT_SLUG)
        self.assertEqual(BlogPost.objects.filter(slug=GTA6_SLEEP_WEIGHT_SLUG).count(), 1)

    def test_gta6_weapons_npc_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_WEAPONS_NPC_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_WEAPONS_NPC_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(
            post.title_fa,
            'GTA 6 شاتگان از هوا درنمیاد؛ مردم فاصله می‌گیرن',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('Rob Nelson', post.body_fa)
        self.assertIn('TGG', post.body_fa)
        self.assertIn('gamesradar.com', post.body_fa)
        self.assertIn('دو کلت مخفی', post.body_fa)
        self.assertIn('دو سلاح بلند', post.body_fa)
        self.assertIn('/blog-media/gta6-weapons-npc-cover.webp', post.body_fa)
        self.assertIn('/blog-media/gta6-weapons-carry.webp', post.body_fa)
        self.assertIn('/blog-media/gta6-weapons-npc-react.webp', post.body_fa)
        self.assertIn(f'/blog/{GTA6_SLEEP_WEIGHT_SLUG}', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('۱۱۰', post.body_fa)
        self.assertNotIn('911', post.body_fa)
        self.assertNotIn('30fps', post.body_fa.lower())
        self.assertNotIn('۳۰fps', post.body_fa)
        self.assertNotIn('اول‌شخص', post.body_fa)
        sleep = BlogPost.objects.get(slug=GTA6_SLEEP_WEIGHT_SLUG)
        self.assertIn(f'/blog/{GTA6_WEAPONS_NPC_SLUG}', sleep.body_fa)
        res = self.client.get(
            reverse('blog-detail', kwargs={'slug': GTA6_WEAPONS_NPC_SLUG})
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_WEAPONS_NPC_SLUG)

    def test_gta6_heat_famitsu_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_HEAT_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_HEAT_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertEqual(
            post.title_fa,
            'بعد از فرار تموم نمی‌شه؛ پلیس ولت نمی‌کنه',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('Rob Nelson', post.body_fa)
        self.assertIn('Famitsu', post.body_fa)
        self.assertIn('gtavice.net', post.body_fa)
        self.assertIn('Heat', post.body_fa)
        self.assertIn('Heat Area', post.body_fa)
        self.assertIn('snap gun', post.body_fa)
        self.assertIn('/blog-media/gta6-heat-cover.webp', post.cover_image)
        self.assertIn('/blog-media/gta6-heat-hud.webp', post.body_fa)
        self.assertIn('/blog-media/gta6-heat-chase.webp', post.body_fa)
        self.assertIn('ساختمون خراب', post.body_fa)
        self.assertIn('/blog-media/gta6-heat-mask.webp', post.body_fa)
        self.assertIn('/blog-media/gta6-heat-car.webp', post.body_fa)
        self.assertNotIn('/blog-media/gta6-heat-cover.webp', post.body_fa)
        self.assertIn('راب نلسون کیست', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn(f'/blog/{GTA6_WEAPONS_NPC_SLUG}', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('لینک فایل لیک', post.body_fa)
        self.assertNotIn('عدد تومان هم نمی‌سازیم', post.body_fa)
        self.assertNotIn('عدد تومان ثابت', post.body_fa)
        self.assertNotIn('ژاپنی اصلی', post.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_HEAT_SLUG}', campaign.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': GTA6_HEAT_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_HEAT_SLUG)

    def test_gta6_album_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_ALBUM_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_ALBUM_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertEqual(
            post.title_fa,
            'لیست آهنگ GTA 6؛ پخش آهنگ GTA 6 این‌جاست',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertNotIn('دانلود', post.title_fa)
        self.assertIn('لیست آهنگ GTA 6', post.excerpt_fa)
        self.assertIn('پخش آهنگ GTA 6', post.excerpt_fa)
        self.assertIn('دانلود آهنگ‌های GTA 6', post.body_fa)
        self.assertLessEqual(len(post.excerpt_fa), 160)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertEqual(post.body_fa.count('<li><strong>'), 78)
        self.assertIn('Hot Together', post.body_fa)
        self.assertIn('Love Is A Long Road', post.body_fa)
        self.assertIn('The Pointer Sisters', post.body_fa)
        self.assertIn('Tom Petty', post.body_fa)
        self.assertIn('Dead to Me', post.body_fa)
        self.assertIn('Maximum Love', post.body_fa)
        self.assertIn('HUSTLER FREESTYLE 1', post.body_fa)
        self.assertIn('Aves 49', post.body_fa)
        self.assertIn('Énergie', post.body_fa)
        self.assertIn('Ma femme guinéenne', post.body_fa)
        self.assertIn('C\'EST GOOD', post.body_fa)
        self.assertIn('https://t.me/coremega_game/69', post.body_fa)
        self.assertIn('پخش آهنگ', post.body_fa)
        self.assertIn('blog-play-note', post.body_fa)
        self.assertIn('/blog-media/gta6-the-album-cover.webp', post.cover_image)
        self.assertIn('/blog-media/gta6-the-album-cover.webp', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn(f'/blog/{GTA6_MIAMI_SIGN_SLUG}', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('لینک فایل لیک', post.body_fa)
        self.assertNotIn('عدد تومان', post.body_fa)
        self.assertNotIn('RHYNO', post.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_ALBUM_SLUG}', campaign.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': GTA6_ALBUM_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_ALBUM_SLUG)

    def test_gta6_retail_poster_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_POSTER_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_POSTER_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertEqual(
            post.title_fa,
            'پوستر GTA 6 رفت روی دیوار فروشگاه بریتانیا',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertLessEqual(len(post.excerpt_fa), 160)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('RockstarINTEL', post.body_fa)
        self.assertIn('Smyths', post.body_fa)
        self.assertIn('A1', post.body_fa)
        self.assertIn('PEGI 18', post.body_fa)
        self.assertIn('۶۷٫۹۹ پوند', post.body_fa)
        self.assertIn('۱۲ نوامبر', post.body_fa)
        self.assertIn('۲۳ سپتامبر', post.body_fa)
        self.assertIn('/blog-media/gta6-retail-case.webp', post.cover_image)
        self.assertIn('/blog-media/gta6-retail-case.webp', post.body_fa)
        self.assertIn('/blog-media/gta6-retail-ultimate.webp', post.body_fa)
        self.assertIn('Vintage Vice City Pack', post.body_fa)
        self.assertIn('GTA BOOM', post.body_fa)
        self.assertNotIn('gta6-collage', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn(f'/blog/{GTA6_MIAMI_SIGN_SLUG}', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('عدد تومان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('گیمینگ‌بایبل', post.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_POSTER_SLUG}', campaign.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': GTA6_POSTER_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_POSTER_SLUG)

    def test_gta6_miami_vice_city_sign_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_MIAMI_SIGN_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{GTA6_MIAMI_SIGN_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-gta6')
        self.assertEqual(
            post.title_fa,
            'تابلوی Vice City رفت روی سقف سالن Heat میامی',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('۹۷۵ هزار دلار', post.body_fa)
        self.assertIn('Kaseya Center', post.body_fa)
        self.assertIn('miamiherald.com', post.body_fa)
        self.assertIn('/blog-media/gta6-miami-vice-city-sign.webp', post.cover_image)
        self.assertIn('/blog-media/gta6-miami-vice-city-sign.webp', post.body_fa)
        self.assertNotIn('gta6-side-parachute', post.body_fa)
        self.assertIn('forbes.com', post.body_fa)
        self.assertIn('Parcel B', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('/landing/gta6', post.body_fa)
        self.assertIn('/game/ps-gta6', post.body_fa)
        self.assertIn(f'/blog/{GTA6_HEAT_SLUG}', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('لینک فایل لیک', post.body_fa)
        self.assertNotIn('عدد تومان', post.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_MIAMI_SIGN_SLUG}', campaign.body_fa)
        res = self.client.get(
            reverse('blog-detail', kwargs={'slug': GTA6_MIAMI_SIGN_SLUG})
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], GTA6_MIAMI_SIGN_SLUG)

    def test_rewritten_crawl_news_are_indexable_originals(self):
        ensure_seo_blog_posts()
        cases = (
            (
                GTA6_UNLOCK_TIMES_SLUG,
                'ps-gta6',
                'ساعت لانچ GTA 6 دور دنیا یکی نیست',
                'eurogamer.net',
                '/landing/gta6',
            ),
            (
                DAWNWALKER_MILLION_SLUG,
                'ps-the-blood-of-dawnwalker',
                'Dawnwalker زد یک میلیون؛ نویسنده برای بعدی',
                'gamesradar.com',
                '/game/ps-the-blood-of-dawnwalker',
            ),
            (
                BF6_RAPID_ROYALE_SLUG,
                'ps-battlefield-6',
                'Battlefield 6 مود سریع Redsec می‌آره',
                'eurogamer.net',
                '/game/ps-battlefield-6',
            ),
        )
        for slug, game_id, title_fa, source_host, hub in cases:
            post = BlogPost.objects.get(slug=slug)
            self.assertEqual(post.source_url, f'{ORIGINAL_SOURCE_PREFIX}{slug}')
            self.assertTrue(post.is_indexable)
            self.assertTrue(post.is_published)
            self.assertEqual(post.related_game_id, game_id)
            self.assertEqual(post.title_fa, title_fa)
            self.assertIn('blog-story-punch', post.body_fa)
            self.assertIn('blog-faq', post.body_fa)
            self.assertIn('آره؛', post.body_fa)
            self.assertIn('خیر؛', post.body_fa)
            self.assertIn(source_host, post.body_fa)
            self.assertIn(hub, post.body_fa)
            self.assertIn('اگه', post.body_fa)
            self.assertNotIn('میلیون تومان', post.body_fa)
            self.assertNotIn('خاطرنشان', post.body_fa)
            res = self.client.get(reverse('blog-detail', kwargs={'slug': slug}))
            self.assertEqual(res.status_code, 200)
            self.assertEqual(res.json()['slug'], slug)
            self.assertTrue(res.json()['isIndexable'])
        bf6 = BlogPost.objects.get(slug='gheymat-account-battlefield-6')
        self.assertIn(f'/blog/{BF6_RAPID_ROYALE_SLUG}', bf6.body_fa)

    def test_admin_edited_crawled_pillar_becomes_indexable(self):
        BlogPost.objects.create(
            slug=GTA6_UNLOCK_TIMES_SLUG,
            source_url=(
                'https://www.eurogamer.net/'
                'gta-6-worldwide-release-unlock-times-ps5-xbox-series-x-s'
            ),
            title_fa='قدیمی',
            excerpt_fa='x',
            body_fa='<p>قدیمی</p>',
            is_published=True,
            is_indexable=False,
            admin_edited=True,
        )
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=GTA6_UNLOCK_TIMES_SLUG)
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertTrue(post.admin_edited)
        self.assertEqual(post.title_fa, 'قدیمی')
        self.assertIn('قدیمی', post.body_fa)

    def test_fc27_early_access_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=FC27_EARLY_ACCESS_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{FC27_EARLY_ACCESS_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-ea-fc-27')
        self.assertEqual(
            post.title_fa,
            'فیفا ۲۷ ارلی‌اکسس ۱۸ سپتامبر؛ رای امتیاز تا ۱۰',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('ea.com', post.body_fa)
        self.assertIn('Destined for Glory', post.body_fa)
        self.assertIn('۱۸ سپتامبر', post.body_fa)
        self.assertIn('۲۵ سپتامبر', post.body_fa)
        self.assertIn('۱۰ سپتامبر', post.body_fa)
        self.assertIn('Ultimate Plus', post.body_fa)
        self.assertIn('EA Play', post.body_fa)
        self.assertIn('/blog-media/fc27-early-access-cover.webp', post.body_fa)
        self.assertIn('/blog-media/fc27-calendar.webp', post.body_fa)
        self.assertIn('/blog-media/fc27-editions-early.webp', post.body_fa)
        self.assertIn('/game/ps-ea-fc-27', post.body_fa)
        self.assertIn('/guides/fc-27', post.body_fa)
        self.assertIn('/blog/gheymat-account-fc-27', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('طبق گزارش', post.body_fa)
        self.assertNotIn('وب‌اپ از ۱۶', post.body_fa)
        self.assertNotIn('وب‌اپ ۱۶', post.body_fa)
        self.assertNotIn('آپدیت امتیاز ۱۰ سپتامبر', post.body_fa)
        self.assertIn('حدس', post.body_fa)
        fc = BlogPost.objects.get(slug='gheymat-account-fc-27')
        self.assertIn(f'/blog/{FC27_EARLY_ACCESS_SLUG}', fc.body_fa)
        self.assertIn(f'/blog/{FC27_LITE_SLUG}', fc.body_fa)
        res = self.client.get(
            reverse('blog-detail', kwargs={'slug': FC27_EARLY_ACCESS_SLUG})
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], FC27_EARLY_ACCESS_SLUG)

    def test_fc27_lite_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=FC27_LITE_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{FC27_LITE_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, 'ps-ea-fc-27')
        self.assertEqual(
            post.title_fa,
            'فیفا ۲۷ Lite رایگانه؛ Kick-Off است نه کل بازی',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertEqual(post.cover_image, '/blog-media/fc27-lite-cover.webp')
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('ea.com', post.body_fa)
        self.assertIn('Kick-Off', post.body_fa)
        self.assertIn('۱۶ UTC', post.body_fa)
        self.assertIn('۲۵ سپتامبر', post.body_fa)
        self.assertIn('EA Play', post.body_fa)
        self.assertIn('/game/ps-ea-fc-27', post.body_fa)
        self.assertIn('/guides/fc-27', post.body_fa)
        self.assertIn(f'/blog/{FC27_EARLY_ACCESS_SLUG}', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('لینک فایل لیک', post.body_fa)
        self.assertNotIn('عدد تومان هم نمی‌سازیم', post.body_fa)
        early = BlogPost.objects.get(slug=FC27_EARLY_ACCESS_SLUG)
        self.assertIn(f'/blog/{FC27_LITE_SLUG}', early.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': FC27_LITE_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], FC27_LITE_SLUG)

    def _assert_october_news_post(self, slug, *, game_id, cover, must_have):
        post = BlogPost.objects.get(slug=slug)
        self.assertEqual(post.source_url, f'{ORIGINAL_SOURCE_PREFIX}{slug}')
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, game_id)
        self.assertEqual(post.cover_image, cover)
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn(f'/game/{game_id}', post.body_fa)
        self.assertTrue('آره؛' in post.body_fa or 'خیر؛' in post.body_fa)
        self.assertTrue(
            any(word in post.body_fa for word in ('می‌شه', 'می‌کنه', 'اگه', 'می‌آد'))
        )
        for needle in must_have:
            self.assertIn(needle, post.body_fa)
        for banned in (
            'میلیون تومان',
            'خاطرنشان',
            'شایان ذکر',
            'لینک فایل لیک',
            'عدد تومان هم نمی‌سازیم',
            'نه از کلیپ لیک',
        ):
            self.assertNotIn(banned, post.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': slug}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], slug)
        return post

    def test_october_gta6_news_posts_are_indexable_originals(self):
        ensure_seo_blog_posts()
        preload = self._assert_october_news_post(
            GTA6_PRELOAD_PRICE_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-official-cover.webp',
            must_have=(
                'gameinformer.com',
                '۱۹ نوامبر',
                '۱۲ نوامبر',
                '۷۹٫۹۹',
                '۹۹٫۹۹',
                'دیسک',
                '/blog-media/gta6-vintage-pack.webp',
                f'/blog/{GTA6_PC_STREAM_SLUG}',
                '/landing/gta6',
            ),
        )
        self.assertEqual(
            preload.title_fa,
            'GTA 6: پیش‌لود ۱۲ نوامبر، قیمت ۷۹٫۹۹ دلار، کد داخل جعبه',
        )
        self._assert_october_news_post(
            GTA6_PC_STREAM_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-jason-lucia-chase.webp',
            must_have=(
                'screenrant.com',
                'Matthew Ball',
                'PC',
                'استریم',
                '/blog-media/gta6-vice-city-night.webp',
                f'/blog/{GTA6_PRELOAD_PRICE_SLUG}',
            ),
        )
        love = self._assert_october_news_post(
            GTA6_LOVE_MAGAZINE_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-jason-lucia-sunset.webp',
            must_have=(
                'gtavice.net',
                'LOVE',
                'Rupert Humphries',
                'Raul',
                'Liberty City',
                '/blog-media/gta6-jason-lucia-quiet.webp',
                f'/blog/{GTA6_WEAPONS_NPC_SLUG}',
            ),
        )
        self.assertIn("D'Agostino", love.body_fa)

    def test_gta6_launch_trailer_original_is_indexable(self):
        ensure_seo_blog_posts()
        post = self._assert_october_news_post(
            GTA6_LAUNCH_TRAILER_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-launch-keyart.webp',
            must_have=(
                'gamesradar.com',
                'rockstargames.com',
                'Flower in a Hurricane',
                'Justice',
                '۱۵ اکتبر',
                '۲۳ مهر',
                '۱۹ نوامبر',
                'PS5',
                'پابند',
                'چی قطعیه',
                'چی شایعه است',
                '/blog-media/gta6-launch-army.webp',
                '/landing/gta6',
                f'/blog/{GTA6_LOVE_MAGAZINE_SLUG}',
                f'/blog/{GTA6_ALBUM_SLUG}',
                'آره؛',
                'خیر؛',
            ),
        )
        self.assertEqual(
            post.title_fa,
            'تریلر لانچ GTA 6 اومد؛ مو بلند Jason و پابند Lucia',
        )
        self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
        self.assertLessEqual(len(post.excerpt_fa), 160)
        for reused in (
            'gta6-jason-lucia-sunset',
            'gta6-jason-lucia-chase',
            'gta6-jason-lucia-quiet',
            'gta6-official-cover',
            'gta6-the-album-cover',
            'gta6-vice-city-night',
            'gta6-collage',
        ):
            self.assertNotIn(reused, post.cover_image)
            self.assertNotIn(reused, post.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_LAUNCH_TRAILER_SLUG}', campaign.body_fa)

    def test_october_25_news_updates_home_thumbnails(self):
        from datetime import timedelta

        from django.utils import timezone

        ensure_seo_blog_posts()
        gta = self._assert_october_news_post(
            GTA6_TV_AD_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-tv-billboard.webp',
            must_have=(
                'polygon.com',
                '۲۰ اکتبر',
                '۲۸ مهر',
                '۱۹ نوامبر',
                'Raul',
                'Xbox',
                'چی قطعیه',
                'چی شایعه است',
                '/blog-media/gta6-tv-iguana.webp',
                '/landing/gta6',
                f'/blog/{GTA6_LAUNCH_TRAILER_SLUG}',
                'آره؛',
                'خیر؛',
            ),
        )
        fc = self._assert_october_news_post(
            FC27_GROUNDS_RESET_SLUG,
            game_id='ps-ea-fc-27',
            cover='/blog-media/fc27-grounds-archetypes.webp',
            must_have=(
                'ea.com',
                'Attacking Positioning',
                'Club Coin',
                '۳۰ مهر',
                'چی قطعیه',
                'چی شایعه است',
                '/guides/fc-27',
                f'/blog/{FC27_UPDATE_SLUG}',
                'آره؛',
                'خیر؛',
            ),
        )
        mw4 = self._assert_october_news_post(
            MW4_LAUNCH_SLUG,
            game_id='ps-call-of-duty-modern-warfare-4-2026',
            cover='/blog-media/mw4-launch-tout.webp',
            must_have=(
                'callofduty.com/blog/2026/10/call-of-duty-modern-warfare-4-live-worldwide-now',
                'callofduty.com/blog/2026/10/call-of-duty-intel-modern-warfare-4-launch-xbox-game-pass',
                '۲۳ اکتبر',
                'Hajin',
                'Game Pass',
                'PS4',
                'Black Ops 7',
                'چی قطعیه',
                'چی شایعه است',
                '/blog-media/mw4-dmz.webp',
                '/blog-media/mw4-campaign.webp',
                'آره؛',
                'خیر؛',
            ),
        )
        for post in (gta, fc, mw4):
            self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
            self.assertLessEqual(len(post.excerpt_fa), 160)
        self.assertEqual(
            gta.title_fa,
            'تبلیغ تلویزیونی GTA 6 آمد؛ همان تریلر با فریم اضافه',
        )
        for banned in (
            'gta6-launch-keyart',
            'gta6-launch-army',
            'gta6-jason-lucia-sunset',
            'gta6-official-cover',
            'gta-0007',
        ):
            self.assertNotIn(banned, gta.cover_image + gta.body_fa)
        for banned in (
            'fc27-standard-keyart',
            'fc27-grounds-bucketball',
            'fc27-title-update',
            'fc27-fut-gallery',
        ):
            self.assertNotIn(banned, fc.cover_image + fc.body_fa)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_TV_AD_SLUG}', campaign.body_fa)

        now = timezone.now()
        BlogPost.objects.exclude(
            slug__in=(MW4_LAUNCH_SLUG, FC27_GROUNDS_RESET_SLUG, GTA6_TV_AD_SLUG)
        ).update(published_at=now - timedelta(days=1))
        BlogPost.objects.filter(slug=MW4_LAUNCH_SLUG).update(published_at=now)
        BlogPost.objects.filter(slug=FC27_GROUNDS_RESET_SLUG).update(
            published_at=now - timedelta(minutes=1)
        )
        BlogPost.objects.filter(slug=GTA6_TV_AD_SLUG).update(
            published_at=now - timedelta(minutes=2)
        )
        res = self.client.get(reverse('blog-home'))
        self.assertEqual(res.status_code, 200)
        rows = res.json()
        self.assertEqual(
            [row['slug'] for row in rows[:3]],
            [MW4_LAUNCH_SLUG, FC27_GROUNDS_RESET_SLUG, GTA6_TV_AD_SLUG],
        )
        covers = {row['slug']: row.get('coverImage') or row.get('cover_image') for row in rows[:3]}
        self.assertEqual(covers[MW4_LAUNCH_SLUG], '/blog-media/mw4-launch-tout.webp')
        self.assertEqual(
            covers[FC27_GROUNDS_RESET_SLUG],
            '/blog-media/fc27-grounds-archetypes.webp',
        )
        self.assertEqual(covers[GTA6_TV_AD_SLUG], '/blog-media/gta6-tv-billboard.webp')

    def test_october_30_news_are_complete_unique_and_newest_first(self):
        ensure_seo_blog_posts()
        specs = (
            (
                GTA6_EDGE_PREVIEW_SLUG,
                'ps-gta6',
                '/blog-media/gta6-edge-robbery.webp',
                (
                    'gtaboom.com',
                    'youtube-nocookie.com/embed/rz1B4B2yBZY',
                    '/blog-media/gta6-launch-trailer-poster.webp',
                    'rockstargames.com/VI/launch-trailer',
                    '۹۰ دقیقه',
                    'Scooter Bros',
                    'WAINK',
                    '/blog-media/gta6-edge-bike.webp',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
            ),
            (
                FC27_BALANCE_UPDATE_SLUG,
                'ps-ea-fc-27',
                '/blog-media/fc27-balance-runs.webp',
                (
                    'ea.com',
                    'v1.2',
                    'فول‌بک',
                    'Kick-Off',
                    'میانهٔ نوامبر',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
            ),
            (
                MW4_POSSESSION_UPDATE_SLUG,
                'ps-call-of-duty-modern-warfare-4-2026',
                '/blog-media/mw4-possession-patch.webp',
                (
                    'twistedvoxel.com',
                    'Possession',
                    'Dynamic Ops',
                    'Hajin',
                    f'/blog/{MW4_LAUNCH_SLUG}',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
            ),
            (
                MW4_ITAEWON_SLUG,
                'ps-call-of-duty-modern-warfare-4-2026',
                '/blog-media/mw4-itaewon-cinematic.webp',
                (
                    'digitaltoday.co.kr',
                    '۱۲ نوامبر',
                    'سه ثانیه',
                    f'/blog/{MW4_POSSESSION_UPDATE_SLUG}',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
            ),
        )
        posts = []
        for slug, game_id, cover, must_have in specs:
            post = self._assert_october_news_post(
                slug,
                game_id=game_id,
                cover=cover,
                must_have=must_have + ('آره؛', 'خیر؛'),
            )
            self.assertGreaterEqual(len(post.title_fa), 40)
            self.assertLessEqual(len(post.title_fa), 60)
            self.assertLessEqual(len(post.excerpt_fa), 160)
            self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
            posts.append(post)

        self.assertEqual(len({post.cover_image for post in posts}), 4)

    def test_november_10_gta6_preload_wave_is_newest_and_indexable(self):
        ensure_seo_blog_posts()
        specs = (
            (
                GTA6_CODE_INBOX_SLUG,
                '/blog-media/gta6-code-inbox-cover.webp',
                (
                    'gameinformer.com',
                    '۱۲ نوامبر',
                    'کد دانلود',
                    'دیسک',
                    f'/blog/{GTA6_PRELOAD_LIVE_SLUG}',
                    f'/blog/{GTA6_PRELOAD_PRICE_SLUG}',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
                'جعبه فیزیکی GTA 6 دیسک ندارد؛ فقط کد دانلود',
            ),
            (
                GTA6_PRELOAD_LIVE_SLUG,
                '/blog-media/gta6-preload-live-cover.webp',
                (
                    'blog.playstation.com',
                    'news.xbox.com',
                    '۲۱۲',
                    '۱۰ نوامبر',
                    '۱۹ آبان',
                    f'/blog/{GTA6_CODE_INBOX_SLUG}',
                    f'/blog/{GTA6_PRELOAD_TRAILER_SLUG}',
                    '/blog-media/gta6-preload-live-cover.webp',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
                'پیش‌لود GTA 6 باز شد؛ حدود ۲۱۲ گیگ جا بگذار',
            ),
            (
                GTA6_PRELOAD_TRAILER_SLUG,
                '/blog-media/gta6-preload-trailer-poster.webp',
                (
                    'sea.ign.com',
                    'youtube-nocookie.com/embed/_yl5ELcmugI',
                    'data-poster="/blog-media/gta6-preload-trailer-poster.webp"',
                    'Blood in Your Eyes',
                    'Tove Lo',
                    f'/blog/{GTA6_LAUNCH_TRAILER_SLUG}',
                    f'/blog/{GTA6_PRELOAD_LIVE_SLUG}',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
                'تریلر پیش‌لود GTA 6 آمد؛ فوتیج تازه ۳۰ ثانیه‌ای',
            ),
        )
        posts = []
        for slug, cover, must_have, title_fa in specs:
            post = self._assert_october_news_post(
                slug,
                game_id='ps-gta6',
                cover=cover,
                must_have=must_have + ('آره؛', 'خیر؛', '/landing/gta6', '/game/ps-gta6'),
            )
            self.assertEqual(post.title_fa, title_fa)
            self.assertGreaterEqual(len(post.title_fa), 40)
            self.assertLessEqual(len(post.title_fa), 60)
            self.assertLessEqual(len(post.excerpt_fa), 160)
            self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
            posts.append(post)

        self.assertEqual(len({post.cover_image for post in posts}), 3)
        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        for slug in (
            GTA6_CODE_INBOX_SLUG,
            GTA6_PRELOAD_LIVE_SLUG,
            GTA6_PRELOAD_TRAILER_SLUG,
        ):
            self.assertIn(f'/blog/{slug}', campaign.body_fa)

        for slug in (
            GTA6_CODE_INBOX_SLUG,
            GTA6_PRELOAD_LIVE_SLUG,
            GTA6_PRELOAD_TRAILER_SLUG,
        ):
            post = BlogPost.objects.get(slug=slug)
            self.assertTrue(post.is_published)
            self.assertTrue(post.is_indexable)

    def test_november_13_gta6_news_is_newest_and_indexable(self):
        ensure_seo_blog_posts()
        specs = (
            (
                GTA6_KOREA_RATING_SLUG,
                '/blog-media/gta6-korea-taegeukgi-cover.webp',
                (
                    'ign.com/articles/gta-6-was-almost-refused-rating-in-south-korea',
                    'کره جنوبی',
                    '۸ به ۱',
                    '۱۶ اکتبر',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
                'GTA 6 در کره جنوبی ممنوع نشد؛ رده بزرگسال گرفت',
            ),
            (
                GTA6_LEONIDA_MAP_SLUG,
                '/blog-media/gta6-leonida-map-leak-cover.webp',
                (
                    'Selfridges',
                    'The Sunshine State',
                    'Vice City',
                    'چی قطعیه',
                    'چی شایعه است',
                ),
                'پوستر نقشه Leonida از ویترین فروشگاه لو رفت',
            ),
            (
                GTA6_PRESALES_SLUG,
                '/blog-media/gta6-sensor-tower-estimate-cover.webp',
                (
                    'Sensor Tower',
                    'Zelnick',
                    '۱۰٫۳۱',
                    'Rockstar رقم را تأیید نکرده',
                    'چی قطعیه',
                    'چی شایعه است',
                    'آره؛',
                ),
                'برآورد یک میلیارد پیش‌فروش GTA 6 تأیید نشد',
            ),
        )
        for slug, cover, must_have, title_fa in specs:
            post = self._assert_october_news_post(
                slug,
                game_id='ps-gta6',
                cover=cover,
                must_have=must_have + ('خیر؛', '/landing/gta6', '/game/ps-gta6'),
            )
            self.assertEqual(post.title_fa, title_fa)
            self.assertGreaterEqual(len(post.title_fa), 40)
            self.assertLessEqual(len(post.title_fa), 60)
            self.assertLessEqual(len(post.excerpt_fa), 160)
            self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
            self.assertNotIn('شفافیت رفرال', post.body_fa)

        korea = BlogPost.objects.get(slug=GTA6_KOREA_RATING_SLUG)
        self.assertNotIn('در کره ممنوع', korea.body_fa)
        self.assertIn('کره جنوبی', korea.title_fa)

        pto = self._assert_october_news_post(
            GTA6_PTO_SURVEY_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-pto-controller-cover.webp',
            must_have=(
                'au.pcmag.com/games/120852/gta-6-gaming-survey-2026',
                'YouGov',
                '۱۲٬۵۳۶٬۲۶۱',
                '۸٫۱۵',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                '/landing/gta6',
                '/game/ps-gta6',
                f'/blog/{GTA6_PRESALES_SLUG}',
                '/blog/khabar-gta-6-merkhasi-artesh-amerika',
            ),
        )
        self.assertEqual(pto.title_fa, '۱۲٫۵ میلیون گیمر برای GTA 6 مرخصی می‌خواهند')
        self.assertGreaterEqual(len(pto.title_fa), 40)
        self.assertLessEqual(len(pto.title_fa), 60)
        self.assertLessEqual(len(pto.excerpt_fa), 160)
        self.assertEqual(pto.body_fa.count('blog-story-punch'), 2)
        self.assertNotIn('شفافیت رفرال', pto.body_fa)

        plea = self._assert_october_news_post(
            GTA6_KURTAJ_PLEA_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-london-court-cover.webp',
            must_have=(
                'polygon.com/gta-6-leak-guilty-plead-arion-kurtaj-rockstar-uber-hack-nov-2026',
                'Arion Kurtaj',
                '۲۵ آبان',
                '۲ آذر',
                '۱۰ میلیون پوند',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌شه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            plea.title_fa,
            'هکر لیک ۲۰۲۲ GTA 6 در دادگاه لندن اقرار کرد',
        )
        self.assertGreaterEqual(len(plea.title_fa), 40)
        self.assertLessEqual(len(plea.title_fa), 60)
        self.assertLessEqual(len(plea.excerpt_fa), 160)
        self.assertEqual(plea.body_fa.count('blog-story-punch'), 2)
        self.assertNotIn('شفافیت رفرال', plea.body_fa)
        self.assertNotIn('فایل لیک', plea.body_fa)

        campaign = BlogPost.objects.get(slug='gheymat-account-gta-6')
        self.assertIn(f'/blog/{GTA6_PTO_SURVEY_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_KURTAJ_PLEA_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_METASCORE_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_WEEKEND_SALES_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_PS_LAUNCH_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_PATCH_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_XBOX_LEAK_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_WEEK1_SALES_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_PC_FAKE_60FPS_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_USER_SCORE_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_PATCH3_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_ONLINE_2027_SLUG}', campaign.body_fa)
        self.assertIn(f'/blog/{GTA6_IRAQ_BAN_SLUG}', campaign.body_fa)

        score = self._assert_october_news_post(
            GTA6_METASCORE_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-metacritic-99-cover.webp',
            must_have=(
                'polygon.com/gta-6-review-roundup',
                'gta6-metacritic-99-page.webp',
                '۱۴۷',
                '۹۹',
                'OpenCritic',
                '۹۸',
                'Ocarina of Time',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(score.title_fa, 'GTA 6 با امتیاز ۹۹ صدر جدول متاکریتیک شد')
        self.assertGreaterEqual(len(score.title_fa), 40)
        self.assertLessEqual(len(score.title_fa), 60)
        self.assertLessEqual(len(score.excerpt_fa), 160)
        self.assertEqual(score.body_fa.count('blog-story-punch'), 2)

        weekend = self._assert_october_news_post(
            GTA6_WEEKEND_SALES_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-side-race.webp',
            must_have=(
                'gamespot.com/articles/gta-6-is-approaching-an-absurd-new-sales-milestone-report-says',
                '۴۴٫۹',
                '۳۲٫۵',
                '۳٫۷۹',
                'Alinea',
                'چی قطعیه',
                'چی شایعه است',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            weekend.title_fa,
            'برآورد آخر هفته GTA 6 به ۴۴٫۹ میلیون نسخه رسید',
        )
        self.assertGreaterEqual(len(weekend.title_fa), 40)
        self.assertLessEqual(len(weekend.title_fa), 60)
        self.assertLessEqual(len(weekend.excerpt_fa), 160)
        self.assertEqual(weekend.body_fa.count('blog-story-punch'), 2)
        self.assertNotIn('فایل لیک', weekend.body_fa)

        launch = self._assert_october_news_post(
            GTA6_PS_LAUNCH_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-side-club.webp',
            must_have=(
                'blog.playstation.com/2026/11/23/thank-you-for-making-grand-theft-auto-vi-the-biggest-launch-in-playstation-history',
                '۳۹ میلیون',
                '۶۸۳ میلیون',
                '۱۷٫۴',
                '۷۰ درصد',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            launch.title_fa,
            'GTA 6 بزرگ‌ترین لانچ تاریخ PlayStation شد',
        )
        self.assertGreaterEqual(len(launch.title_fa), 40)
        self.assertLessEqual(len(launch.title_fa), 60)
        self.assertLessEqual(len(launch.excerpt_fa), 160)
        self.assertEqual(launch.body_fa.count('blog-story-punch'), 2)

        patch = self._assert_october_news_post(
            GTA6_PATCH_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-side-gym.webp',
            must_have=(
                'polygon.com/gta-6-update-today-ver-01002002-where-is-ps5-xbox-download-size-patch-notes',
                '۰۱٫۰۰۲٫۰۰۲',
                '۶۰۳٫۸',
                'Wanted',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(patch.title_fa, 'آپدیت اول GTA 6 کرش و Wanted را درست کرد')
        self.assertGreaterEqual(len(patch.title_fa), 40)
        self.assertLessEqual(len(patch.title_fa), 60)
        self.assertLessEqual(len(patch.excerpt_fa), 160)
        self.assertEqual(patch.body_fa.count('blog-story-punch'), 2)

        leak = self._assert_october_news_post(
            GTA6_XBOX_LEAK_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-side-tv.webp',
            must_have=(
                'gamespot.com/articles/gta-6-hacker-releases-full-xbox-build-and-pc-modders-are-already-trying-to-get-it-running',
                'صفحه سیاه',
                'چی قطعیه',
                'چی شایعه است',
                'خیر؛',
                'اگه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            leak.title_fa,
            'بیلد لیک‌شده GTA 6 روی PC هنوز بازی نمی‌شود',
        )
        self.assertGreaterEqual(len(leak.title_fa), 40)
        self.assertLessEqual(len(leak.title_fa), 60)
        self.assertLessEqual(len(leak.excerpt_fa), 160)
        self.assertEqual(leak.body_fa.count('blog-story-punch'), 2)
        self.assertNotIn('فایل لیک', leak.body_fa)
        self.assertNotIn('.exe', leak.body_fa)

        week1 = self._assert_october_news_post(
            GTA6_WEEK1_SALES_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-week1-53m-cover.webp',
            must_have=(
                'alineaanalytics.substack.com/p/grand-theft-auto-6-a-week-in',
                '۵۳ میلیون',
                '۴٫۷ میلیارد',
                '۷۵٫۷ درصد',
                '۲۴٫۳ درصد',
                '۳۲٫۵ میلیون',
                '۳٫۷۹ میلیارد',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            week1.title_fa,
            'فروش هفته اول GTA 6 به برآورد ۵۳ میلیون نسخه رسید',
        )
        self.assertGreaterEqual(len(week1.title_fa), 40)
        self.assertLessEqual(len(week1.title_fa), 60)
        self.assertLessEqual(len(week1.excerpt_fa), 160)
        self.assertEqual(week1.body_fa.count('blog-story-punch'), 2)

        pc_fake = self._assert_october_news_post(
            GTA6_PC_FAKE_60FPS_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-pc-malware-60fps-cover.webp',
            must_have=(
                'clubic.com/actualite-641485-gta-6-sur-pc-deux-faux-portages-piegeaient-les-joueurs-sur-github.html',
                '01net.com/actualites/gta-6-sur-pc-les-60-fps-sont-atteints-mais-il-y-a-un-gros-probleme.html',
                'Bitdefender',
                'ClickFix',
                '۲۱٫۶ فریم',
                '۱۲۰ فریم',
                '۳٬۰۰۷',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            pc_fake.title_fa,
            'پورت جعلی PC بازی GTA 6 بدافزار بود؛ ۶۰ فریم واقعی نیست',
        )
        self.assertGreaterEqual(len(pc_fake.title_fa), 40)
        self.assertLessEqual(len(pc_fake.title_fa), 60)
        self.assertLessEqual(len(pc_fake.excerpt_fa), 160)
        self.assertEqual(pc_fake.body_fa.count('blog-story-punch'), 2)
        self.assertNotIn('nkrnl', pc_fake.body_fa)
        self.assertNotIn('فایل لیک', pc_fake.body_fa)

        user_score = self._assert_october_news_post(
            GTA6_USER_SCORE_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-metacritic-user-56-cover.webp',
            must_have=(
                'gamekult.com/actualite/gta-6-vs-zelda-ocarina-of-time-la-guerre-absurde-du-review-bombing-eclate-sur-metacritic-3050873236.html',
                '۵٫۶',
                '۹۹',
                '۱۰ هزار',
                '۳۶ ساعت',
                'Ocarina of Time',
                '۸٫۳',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                'نمی‌کنه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(
            user_score.title_fa,
            'امتیاز کاربران GTA 6 در متاکریتیک ۵٫۶ شد؛ متاسکور ۹۹',
        )
        self.assertGreaterEqual(len(user_score.title_fa), 40)
        self.assertLessEqual(len(user_score.title_fa), 60)
        self.assertLessEqual(len(user_score.excerpt_fa), 160)
        self.assertEqual(user_score.body_fa.count('blog-story-punch'), 2)

        patch3 = self._assert_october_news_post(
            GTA6_PATCH3_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-patch-dec8-cover.webp',
            must_have=(
                'digitalfoundry.net/news/2026/12/third-gta-6-patch',
                '۱٫۰۰۳٫۰۰۱',
                'Fully Catered',
                'Power Play',
                'The Cartel Heist',
                '۶۰۰ مگابایت',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(patch3.body_fa.count('blog-story-punch'), 2)
        self.assertGreaterEqual(len(patch3.title_fa), 40)
        self.assertLessEqual(len(patch3.title_fa), 60)

        online = self._assert_october_news_post(
            GTA6_ONLINE_2027_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-online-2027-cover.webp',
            must_have=(
                'gamespot.com/articles/gta-6-online-might-not-be-here-for-a-while-report-says/',
                'تابستان ۲۰۲۷',
                'Kotaku',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(online.body_fa.count('blog-story-punch'), 2)

        iraq = self._assert_october_news_post(
            GTA6_IRAQ_BAN_SLUG,
            game_id='ps-gta6',
            cover='/blog-media/gta6-iraq-ban-cover.webp',
            must_have=(
                'aljazeera.com/news/2026/12/10/iraq-bans-grand-theft-auto-vi',
                '۲۰ هزار دلار',
                '۳۰ میلیون دینار',
                'چی قطعیه',
                'چی شایعه است',
                'آره؛',
                'خیر؛',
                'اگه',
                '/landing/gta6',
                '/game/ps-gta6',
            ),
        )
        self.assertEqual(iraq.body_fa.count('blog-story-punch'), 2)

        res = self.client.get(reverse('blog-home'))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(
            [row['slug'] for row in res.json()[:3]],
            [
                GTA6_IRAQ_BAN_SLUG,
                GTA6_ONLINE_2027_SLUG,
                GTA6_PATCH3_SLUG,
            ],
        )

    def test_october_fc27_news_posts_are_indexable_originals(self):
        ensure_seo_blog_posts()
        reviews = self._assert_october_news_post(
            FC27_REVIEWS_SLUG,
            game_id='ps-ea-fc-27',
            cover='/blog-media/fc27-standard-keyart.webp',
            must_have=(
                'metacritic.com',
                '۷۵',
                '۲٫۳',
                'The Grounds',
                'Raijin',
                '/blog-media/fc27-fut-gallery.webp',
                '/blog-media/fc27-grounds-bucketball.webp',
                f'/blog/{FC27_UPDATE_SLUG}',
                '/guides/fc-27',
            ),
        )
        self.assertIn('تخمین', reviews.body_fa)
        update = self._assert_october_news_post(
            FC27_UPDATE_SLUG,
            game_id='ps-ea-fc-27',
            cover='/blog-media/fc27-title-update.webp',
            must_have=(
                'ea.com',
                'v1.0.4',
                '۲۲ اکتبر',
                '۳ دسامبر',
                'Liga MX',
                '/blog-media/fc27-grounds-bucketball.webp',
                f'/blog/{FC27_REVIEWS_SLUG}',
                f'/blog/{FC27_LITE_SLUG}',
            ),
        )
        self.assertNotIn('امروز', update.body_fa)

    def test_crawled_dune_solo_mode_is_adopted_and_rewritten(self):
        old_slug = 'dune-awakening-mmo-3e0ee18a'
        crawled = BlogPost.objects.create(
            slug=old_slug,
            source_url=(
                'https://www.gamesradar.com/games/survival/'
                'dune-awakening-lead-says-the-mmo-can-be-a-really-great-solo-experience-'
                'but-if-players-expect-it-to-be-like-the-last-of-us-theyre-probably-'
                'barking-at-the-wrong-tree/'
            ),
            title_fa='بازی Dune: Awakening می گوید که MMO می تواند یک تجربه',
            excerpt_fa='ترجمه ماشینی ناقص Last of Us',
            body_fa='<p>در این خبر کاربران می‌توانند مشاهده کنند. به درخت اشتباهی پارس می کنند.</p>',
            is_published=True,
            related_game_id='ps-dune-awakening',
        )

        ensure_seo_blog_posts()

        self.assertFalse(BlogPost.objects.filter(slug=old_slug).exists())
        post = BlogPost.objects.get(pk=crawled.pk)
        self.assertEqual(post.slug, DUNE_SOLO_SLUG)
        self.assertEqual(
            post.source_url,
            f'{ORIGINAL_SOURCE_PREFIX}{DUNE_SOLO_SLUG}',
        )
        self.assertTrue(post.is_indexable)
        self.assertEqual(
            post.title_fa,
            'Dune: Awakening تک‌نفره می‌شه؛ Last of Us نیست',
        )
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertEqual(post.related_game_id, 'ps-dune-awakening')
        self.assertIn('blog-story-punch', post.body_fa)
        self.assertIn('Joel Bylos', post.body_fa)
        self.assertIn('Funcom', post.body_fa)
        self.assertIn('The Last of Us', post.body_fa)
        self.assertIn('Gamescom', post.body_fa)
        self.assertIn('gamesradar.com', post.body_fa)
        self.assertIn('/game/ps-dune-awakening', post.body_fa)
        self.assertIn('blog-faq', post.body_fa)
        self.assertIn('می‌شه', post.body_fa)
        self.assertIn('اگه', post.body_fa)
        self.assertNotIn('میلیون تومان', post.body_fa)
        self.assertNotIn('خاطرنشان', post.body_fa)
        self.assertNotIn('پارس می کنند', post.body_fa)
        self.assertNotIn('mashup', post.body_fa.lower())
        res = self.client.get(reverse('blog-detail', kwargs={'slug': DUNE_SOLO_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], DUNE_SOLO_SLUG)
        self.assertEqual(BlogPost.objects.filter(slug=DUNE_SOLO_SLUG).count(), 1)

    def test_aion2_launch_original_is_indexable_without_ps_price(self):
        ensure_seo_blog_posts()
        post = BlogPost.objects.get(slug=AION2_LAUNCH_SLUG)
        self.assertEqual(post.source_url, f'{ORIGINAL_SOURCE_PREFIX}{AION2_LAUNCH_SLUG}')
        self.assertTrue(post.is_indexable)
        self.assertTrue(post.is_published)
        self.assertEqual(post.related_game_id, '')
        self.assertEqual(post.title_fa, 'Aion 2 رایگان اومد؛ روز اول بالای ۴۰۰ هزار نفر')
        self.assertGreaterEqual(len(post.title_fa), 40)
        self.assertLessEqual(len(post.title_fa), 60)
        self.assertEqual(post.cover_image, '/blog-media/aion2-boss.webp')
        self.assertEqual(post.body_fa.count('blog-story-punch'), 2)
        self.assertIn('چی قطعیه', post.body_fa)
        self.assertIn('چی شایعه است', post.body_fa)
        self.assertIn('gamespress.com', post.body_fa)
        self.assertIn('thegamer.com', post.body_fa)
        self.assertIn('store.steampowered.com', post.body_fa)
        self.assertIn('/blog-media/aion2-flight.webp', post.body_fa)
        self.assertIn('/blog-media/aion2-combat.webp', post.body_fa)
        self.assertIn('/blog-media/aion2-dive.webp', post.body_fa)
        self.assertIn('آره؛', post.body_fa)
        self.assertIn('خیر؛', post.body_fa)
        self.assertIn('۳۹۷٬۹۰۵', post.body_fa)
        self.assertNotIn('/game/', post.body_fa)
        for banned in (
            'میلیون تومان',
            'عدد تومان',
            'لینک فایل لیک',
            'خاطرنشان',
            'نه از کلیپ لیک',
        ):
            self.assertNotIn(banned, post.body_fa)
        res = self.client.get(reverse('blog-detail', kwargs={'slug': AION2_LAUNCH_SLUG}))
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()['slug'], AION2_LAUNCH_SLUG)
