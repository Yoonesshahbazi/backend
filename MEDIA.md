# Media storage — admin is source of truth

Uploads from Coremega Admin (`POST /api/v1/manage/media/upload/`) must survive API redeploys.
Postgres already persists field values (`Game.cover`, banners, blog covers, store logos); **file bytes** need Volume or S3.

## Production setup (Railway)

Already recommended / applied for Coremega:

1. Volume on **api** service, mount path `/data` (name: `api-volume`)
2. Env: `MEDIA_ROOT=/data/media`
3. Env: `COVER_REPAIR_ON_BOOT=0` (boot repair must not overwrite admin media)
4. `DATABASE_URL` → managed Postgres (not container SQLite)

After changing Volume/env, redeploy the **api** service once so `/data` is mounted.

## Option B — S3 / Cloudflare R2

```
AWS_STORAGE_BUCKET_NAME=...
AWS_ACCESS_KEY_ID=...
AWS_SECRET_ACCESS_KEY=...
AWS_S3_REGION_NAME=auto
AWS_S3_ENDPOINT_URL=https://....r2.cloudflarestorage.com
AWS_S3_CUSTOM_DOMAIN=cdn.example.com   # optional
MEDIA_CDN_URL=https://cdn.example.com  # optional
AWS_DEFAULT_ACL=public-read
```

Front optional: `VITE_MEDIA_CDN_URL=https://cdn.example.com`

## What must not overwrite admin media

- `seed_coremega` preserves existing `/media/` and absolute `http(s)` covers/banners
- `repair_game_covers` / boot repair: with durable storage, only fills **empty** covers
- Prefer storing relative `/media/...` paths in DB (admin `ImageUploadField` does this)

## Speed

On upload: resize + WebP. Serve: long `Cache-Control` on `/media/`.
