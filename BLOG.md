# Blog crawl (Trusted Sites → Persian posts)

## Sources (admin: سایت‌های معتبر)
Kotaku, IGN, GameSpot, GamesRadar, **Eurogamer** — add more from the admin panel.

## Catalog filter (important)
Crawl **only** ingest articles whose **title** matches a catalog game
(title / franchise / version). Summary-only mentions are ignored.
Off-topic hardware / movie / business news is skipped.
Matched posts get a `/game/{id}` CTA and `is_indexable=True` when quality gates pass.

Backfill existing posts:
`python manage.py enrich_blog_catalog`

## Blog paths (priority)
1. **Primary — crawl** (`کراول بلاگ` / Trusted Sites): catalog-matched news only
   (title/franchise/version). Off-topic skipped. Indexable when quality gates pass.
2. **Secondary — writer** (`نویسنده دستی` / `/blog-writer`): Liara drafts a
   Coremega-original piece (not a translation). Shows in the site **news** list;
   the buying-guide belt stays for seeded SEO guides only.

Writer flow:
1. موضوع + زمینهٔ خبر (الهام) + اختیاری `gameId`
2. `POST /api/v1/manage/blog-writer/draft/` → پیش‌نویس با لیارا
3. ویرایش → `POST .../blog-writer/publish/` → `source_url` تحت
   `https://coremega.ir/original/`

Same env as blog voice: `BLOG_VOICE_API_KEY`, `BLOG_VOICE_BASE_URL`, `BLOG_VOICE_MODEL`.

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
   - Optional LLM (Liara OpenAI-compatible): set `BLOG_VOICE_API_KEY` + `BLOG_VOICE_BASE_URL`
     (**must** be `https://ai.liara.ir/api/v1/<workspaceId>` — bare `/api` 404s and
     leaves English). Default model: `google/gemini-2.5-flash-lite`
     (`BLOG_VOICE_MODEL`). Liara holds a **per-model minimum wallet**
     (e.g. gpt-4o-mini may require ~60k تومان) — that is a hold, not a per-call
     charge. If logs show «خطای ارائه دهنده» / `balance must be higher`, either
     top up above that floor or switch to a cheaper model
     (`google/gemini-2.5-flash-lite` or `openai/gpt-5-nano`). A process-level
     circuit breaker then skips further LLM calls so crawl does not spam Liara;
     offline colloquial rewrite still runs.
     Quotes/dialogue must be Persian; if the LLM fails or leaves English, crawl
     falls back to Google Translate + offline colloquial voice.
     See https://docs.liara.ir/ai/openai/

Re-voice existing posts:
`python manage.py reformat_blog_posts --published --retranslate` (add `--retranslate` to pull English again)

## Archive prune
After each crawl: crawled news (not `original/`) is unpublished down to the **28 newest**.
Off-topic hardware/MCU and Error-500 shells are unpublished.

**Original SEO posts** (`source_url` starting with `https://coremega.ir/original/`) are **never pruned**.

## Original SEO posts (Wave 4)
```bash
python manage.py seed_seo_blog_posts
```
Also auto-upserted at the start of each crawl. Edit content in `apps/common/seo_blog_posts.py`.
