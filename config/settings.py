"""
Django settings for Coremega API.
"""
from pathlib import Path
import os

import dj_database_url
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent

DEBUG = os.environ.get('DJANGO_DEBUG', '0') == '1'

_secret = (os.environ.get('DJANGO_SECRET_KEY') or '').strip()
if _secret:
    SECRET_KEY = _secret
elif DEBUG:
    SECRET_KEY = 'dev-only-coremega-change-me-in-production'
else:
    raise ImproperlyConfigured(
        'DJANGO_SECRET_KEY is required when DJANGO_DEBUG is not 1'
    )

ALLOWED_HOSTS = [
    h.strip()
    for h in os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,0.0.0.0').split(',')
    if h.strip()
]

CSRF_TRUSTED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        'CSRF_TRUSTED_ORIGINS',
        (
            'http://localhost:5173,http://127.0.0.1:5173,'
            'http://localhost:5174,http://127.0.0.1:5174,'
            'http://localhost:5175,http://127.0.0.1:5175,'
            'https://coremega.ir,https://www.coremega.ir,'
            'https://admin.coremega.ir,https://partner.coremega.ir,'
            'https://admin-coremega.ir,https://www.admin-coremega.ir,'
            'https://vendure-cormega.ir,https://www.vendure-cormega.ir,'
            'https://coremega-front.vercel.app,https://coremega-admin.vercel.app,'
            'https://coremega-partner.vercel.app'
        ),
    ).split(',')
    if o.strip()
]

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    # third-party
    'rest_framework',
    'rest_framework.authtoken',
    'corsheaders',
    # local
    'apps.common.apps.CommonConfig',
    'apps.catalog',
    'apps.marketplace.apps.MarketplaceConfig',
    'apps.reviews',
    'apps.cart',
    'apps.accounts',
    'apps.orders',
    'apps.dashboard',
    'apps.partner.apps.PartnerConfig',
    'apps.support.apps.SupportConfig',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

_db_default = f"sqlite:///{(BASE_DIR / 'db.sqlite3').as_posix()}"
DATABASES = {
    'default': dj_database_url.config(
        default=_db_default,
        conn_max_age=600,
    )
}

if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    USE_X_FORWARDED_HOST = True
    SECURE_SSL_REDIRECT = os.environ.get('DJANGO_SECURE_SSL_REDIRECT', '1') == '1'
    SECURE_HSTS_SECONDS = int(os.environ.get('DJANGO_SECURE_HSTS_SECONDS', '31536000'))
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = 'same-origin'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'fa-ir'
TIME_ZONE = 'Asia/Tehran'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# --- Media persistence -------------------------------------------------
# Railway Volume: mount a volume at /data and set MEDIA_ROOT=/data/media
# (or leave unset — auto-detects /data/media when the directory exists).
_volume_media = Path('/data/media')
MEDIA_ROOT = Path(
    os.environ.get(
        'MEDIA_ROOT',
        str(_volume_media if _volume_media.parent.exists() else (BASE_DIR / 'media')),
    )
)
MEDIA_URL = os.environ.get('MEDIA_URL', '/media/')
MEDIA_UPLOAD_MAX_BYTES = int(os.environ.get('MEDIA_UPLOAD_MAX_BYTES', str(5 * 1024 * 1024)))
MEDIA_VOICE_UPLOAD_MAX_BYTES = int(
    os.environ.get('MEDIA_VOICE_UPLOAD_MAX_BYTES', str(200 * 1024 * 1024))
)
# Must be at least the voice cap, or Django raises RequestDataTooBig before we save.
DATA_UPLOAD_MAX_MEMORY_SIZE = int(
    os.environ.get(
        'DATA_UPLOAD_MAX_MEMORY_SIZE',
        str(MEDIA_VOICE_UPLOAD_MAX_BYTES + 2 * 1024 * 1024),
    )
)
# Keep large voice files on disk instead of RAM until we persist them.
FILE_UPLOAD_MAX_MEMORY_SIZE = int(
    os.environ.get('FILE_UPLOAD_MAX_MEMORY_SIZE', str(10 * 1024 * 1024))
)
# Optional CDN / public API origin for absolute media URLs
MEDIA_CDN_URL = os.environ.get('MEDIA_CDN_URL', '').rstrip('/')
PUBLIC_API_ORIGIN = os.environ.get(
    'PUBLIC_API_ORIGIN',
    'https://api-production-1eef8.up.railway.app' if not DEBUG else '',
).rstrip('/')
# Browser-facing site (Vercel). /go and /media must use this, not PUBLIC_API_ORIGIN —
# in-region TLS to *.arvancaas.ir / Arvan S3 often times out.
PUBLIC_SITE_ORIGIN = os.environ.get('PUBLIC_SITE_ORIGIN', 'https://coremega.ir').rstrip('/')
# When browser calls api.coremega.ir (no Vercel /api proxy), set AUTH_COOKIE_DOMAIN=.coremega.ir
AUTH_COOKIE_DOMAIN = (os.environ.get('AUTH_COOKIE_DOMAIN') or '').strip() or None

# Default: filesystem (local or Railway Volume). Swap to S3 when bucket is set.
STORAGES = {
    'default': {
        'BACKEND': 'django.core.files.storage.FileSystemStorage',
        'OPTIONS': {
            'location': str(MEDIA_ROOT),
            'base_url': MEDIA_URL,
        },
    },
    'staticfiles': {
        'BACKEND': 'whitenoise.storage.CompressedStaticFilesStorage',
    },
}

# S3-compatible (AWS S3, Cloudflare R2, MinIO, …)
_AWS_BUCKET = os.environ.get('AWS_STORAGE_BUCKET_NAME', '').strip()
if _AWS_BUCKET:
    AWS_STORAGE_BUCKET_NAME = _AWS_BUCKET
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID', '')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY', '')
    AWS_S3_REGION_NAME = os.environ.get('AWS_S3_REGION_NAME', 'auto')
    AWS_S3_ENDPOINT_URL = os.environ.get('AWS_S3_ENDPOINT_URL') or None
    AWS_S3_CUSTOM_DOMAIN = os.environ.get('AWS_S3_CUSTOM_DOMAIN') or (
        MEDIA_CDN_URL.replace('https://', '').replace('http://', '') or None
    )
    AWS_DEFAULT_ACL = os.environ.get('AWS_DEFAULT_ACL', 'public-read')
    AWS_QUERYSTRING_AUTH = False
    AWS_S3_FILE_OVERWRITE = False
    AWS_S3_OBJECT_PARAMETERS = {
        'CacheControl': 'public, max-age=2592000, immutable',
    }
    AWS_LOCATION = os.environ.get('AWS_LOCATION', 'media')
    STORAGES['default'] = {
        'BACKEND': 'storages.backends.s3boto3.S3Boto3Storage',
    }
    if MEDIA_CDN_URL:
        MEDIA_URL = MEDIA_CDN_URL.rstrip('/') + '/'
    elif AWS_S3_CUSTOM_DOMAIN:
        MEDIA_URL = f'https://{AWS_S3_CUSTOM_DOMAIN.rstrip("/")}/'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CORS_ALLOWED_ORIGINS = [
    o.strip()
    for o in os.environ.get(
        'CORS_ALLOWED_ORIGINS',
        (
            'http://localhost:5173,http://127.0.0.1:5173,'
            'http://localhost:5174,http://127.0.0.1:5174,'
            'http://localhost:5175,http://127.0.0.1:5175,'
            'https://coremega.ir,https://www.coremega.ir,'
            'https://admin.coremega.ir,https://partner.coremega.ir,'
            'https://admin-coremega.ir,https://www.admin-coremega.ir,'
            'https://vendure-cormega.ir,https://www.vendure-cormega.ir,'
            'https://coremega-front.vercel.app,https://coremega-admin.vercel.app,'
            'https://coremega-partner.vercel.app,'
            'https://coremega-psi.vercel.app'
        ),
    ).split(',')
    if o.strip()
]
# Always allow production surfaces (even if env list is incomplete).
for _origin in (
    'https://coremega.ir',
    'https://www.coremega.ir',
    'https://admin.coremega.ir',
    'https://partner.coremega.ir',
    'https://admin-coremega.ir',
    'https://www.admin-coremega.ir',
    'https://vendure-cormega.ir',
    'https://www.vendure-cormega.ir',
    'https://coremega-admin.vercel.app',
    'https://coremega-front.vercel.app',
    'https://coremega-partner.vercel.app',
):
    if _origin not in CORS_ALLOWED_ORIGINS:
        CORS_ALLOWED_ORIGINS.append(_origin)

PARTNER_ORIGIN = os.environ.get(
    'PARTNER_ORIGIN', 'https://partner.coremega.ir'
).rstrip('/')
CORS_ALLOW_CREDENTIALS = True
# Local Vite may print LAN URLs (10.x / 192.168 / Tailscale). DEBUG only.
CORS_ALLOWED_ORIGIN_REGEXES = []
if DEBUG:
    CORS_ALLOWED_ORIGIN_REGEXES = [
        r'^http://(localhost|127\.0\.0\.1|\[::1\]):(5173|5174|5175)$',
        (
            r'^http://('
            r'10\.\d{1,3}\.\d{1,3}\.\d{1,3}|'
            r'192\.168\.\d{1,3}\.\d{1,3}|'
            r'172\.(1[6-9]|2\d|3[0-1])\.\d{1,3}\.\d{1,3}|'
            r'198\.1[89]\.\d{1,3}\.\d{1,3}|'
            r'100\.(6[4-9]|[7-9]\d|1[01]\d|12[0-7])\.\d{1,3}\.\d{1,3}'
            r'):(5173|5174|5175)$'
        ),
    ]

_DEFAULT_RENDERERS = [
    'djangorestframework_camel_case.render.CamelCaseJSONRenderer',
]
if DEBUG:
    _DEFAULT_RENDERERS.append('rest_framework.renderers.BrowsableAPIRenderer')

_redis_url = (
    os.environ.get('REDIS_URL')
    or os.environ.get('REDIS_PRIVATE_URL')
    or ''
).strip()
if _redis_url:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.redis.RedisCache',
            'LOCATION': _redis_url,
        }
    }
else:
    CACHES = {
        'default': {
            'BACKEND': 'django.core.cache.backends.locmem.LocMemCache',
            'LOCATION': 'coremega-throttle',
        }
    }

REST_FRAMEWORK = {
    'DEFAULT_RENDERER_CLASSES': tuple(_DEFAULT_RENDERERS),
    'DEFAULT_PARSER_CLASSES': (
        'djangorestframework_camel_case.parser.CamelCaseJSONParser',
        'rest_framework.parsers.FormParser',
        'rest_framework.parsers.MultiPartParser',
    ),
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'apps.common.authentication.CookieTokenAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': (
        'rest_framework.permissions.IsAuthenticated',
    ),
    'DEFAULT_THROTTLE_RATES': {
        'login': os.environ.get('THROTTLE_LOGIN', '10/min'),
        'like': os.environ.get('THROTTLE_LIKE', '60/min'),
        'postback': os.environ.get('THROTTLE_POSTBACK', '120/min'),
        'analytics': os.environ.get('THROTTLE_ANALYTICS', '60/min'),
    },
    'JSON_UNDERSCOREIZE': {
        'no_underscore_before_number': True,
    },
}

# --- Observability (optional) ----------------------------------------------
# Set SENTRY_DSN on Railway to enable. No-op when unset.
_SENTRY_DSN = (os.environ.get('SENTRY_DSN') or '').strip()
if _SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=_SENTRY_DSN,
        integrations=[DjangoIntegration()],
        traces_sample_rate=float(
            os.environ.get('SENTRY_TRACES_SAMPLE_RATE', '0.05') or '0.05'
        ),
        profiles_sample_rate=float(
            os.environ.get('SENTRY_PROFILES_SAMPLE_RATE', '0.0') or '0.0'
        ),
        send_default_pii=False,
        environment=os.environ.get(
            'SENTRY_ENVIRONMENT',
            'development' if DEBUG else 'production',
        ),
        release=os.environ.get('RAILWAY_GIT_COMMIT_SHA')
        or os.environ.get('SENTRY_RELEASE')
        or None,
    )
