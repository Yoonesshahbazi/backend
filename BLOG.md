# Blog crawl (Trusted Sites → Persian posts)

## Sources (admin: سایت‌های معتبر)
Kotaku, IGN, GameSpot, GamesRadar — add more from the admin panel.

## Schedule
Every **5 hours**:
- Env on API: `BLOG_CRON_INLINE=1` (in-process cron), **or**
- Railway Cron / external: `python manage.py crawl_blog_posts --seed --per-site 1`

## Manual
Admin → سایت‌های معتبر → «کراول الان»
or `POST /api/v1/manage/sync/blog/` `{ "perSite": 1 }`

## Translate + voice
1. `deep-translator` (Google) → Persian
2. Gen Z UX rewrite (`apps/common/blog_voice.py`) → محاوره‌ای، کوتاه، قابل‌فهم
   - Offline colloquial map always runs
   - Optional LLM: set `BLOG_VOICE_API_KEY` (+ optional `BLOG_VOICE_BASE_URL`, `BLOG_VOICE_MODEL`)

Re-voice existing posts:
`python manage.py reformat_blog_posts` (add `--retranslate` to pull English again)

## Archive prune
After each crawl: if `BlogPost` count ≥ **60**, the **50 oldest** (by `crawled_at`) are deleted automatically (~10 remain).

**Original SEO posts** (`source_url` starting with `https://coremega.ir/original/`) are **never pruned**.

## Original SEO posts (Wave 4)
```bash
python manage.py seed_seo_blog_posts
```
Also auto-upserted at the start of each crawl. Edit content in `apps/common/seo_blog_posts.py`.
