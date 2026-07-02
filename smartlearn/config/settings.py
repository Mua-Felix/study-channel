import os
from pathlib import Path
from decouple import config
import dj_database_url

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-me')
DEBUG = config('DEBUG', default=True, cast=bool)
ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')

DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'django.contrib.humanize',
]

THIRD_PARTY_APPS = [
    'crispy_forms',
    'crispy_bootstrap5',
    'channels',
]

LOCAL_APPS = [
    'apps.accounts',
    'apps.students',
    'apps.parents',
    'apps.lecturers',
    'apps.courses',
    'apps.attendance',
    'apps.assignments',
    'apps.examinations',
    'apps.grading',
    'apps.lms',
    'apps.finance',
    'apps.subscriptions',
    'apps.communication',
    'apps.notifications',
    'apps.analytics',
    'apps.ai_assistant',
    'apps.administration',
    'apps.live_classes',   # WebRTC live video classes
    'apps.marks',          # CA & Exam marks management
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.locale.LocaleMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    # ── SmartLearn custom middleware ──────────────────────────────────
    # Blocks unverified users from accessing any dashboard
    'core.middleware.VerificationMiddleware',
    # Blocks users from accessing features outside their role
    'core.middleware.RoleAccessMiddleware',
]

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
                # SmartLearn: injects unread_notifications + site_announcements
                'core.context_processors.global_context',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'
ASGI_APPLICATION = 'config.asgi.application'

import dj_database_url

# ─── DATABASE CONFIGURATION ───────────────────────────────────────────────────
# Uses PostgreSQL in production / DATABASE_URL env var.
# Falls back to SQLite for local dev when DATABASE_URL is not set.
# To use PostgreSQL locally, set DATABASE_URL in your .env file:
#   DATABASE_URL=postgres://smartlearn_user:yourpassword@localhost:5432/smartlearn_db
_db_url = config('DATABASE_URL', default='')

if _db_url:
    # Parse DATABASE_URL (supports postgres://, postgresql://)
    DATABASES = {
        'default': dj_database_url.parse(
            _db_url,
            conn_max_age=600,          # Keep connections alive 10 min
            conn_health_checks=True,   # Auto-reconnect on stale connections
        )
    }
else:
    # SQLite fallback for quick local dev (no Postgres required)
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'database' / 'sqlite3.db',
        }
    }
# ──────────────────────────────────────────────────────────────────────────────

AUTH_USER_MODEL = 'accounts.CustomUser'

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

from django.utils.translation import gettext_lazy as _

LANGUAGE_CODE = 'en'
TIME_ZONE = 'Africa/Douala'
USE_I18N = True
USE_L10N = True
USE_TZ = True

# ─── Languages supported by SmartLearn ────────────────────────────────────────
LANGUAGES = [
    ('en', _('English')),
    ('fr', _('Français')),
]

# Where Django looks for .po / .mo translation files
LOCALE_PATHS = [
    BASE_DIR / 'locale',
]

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [BASE_DIR / 'static']
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

CRISPY_ALLOWED_TEMPLATE_PACKS = 'bootstrap5'
CRISPY_TEMPLATE_PACK = 'bootstrap5'

LOGIN_URL = '/accounts/login/'
LOGIN_REDIRECT_URL = '/dashboard/'
LOGOUT_REDIRECT_URL = '/accounts/login/'

# Email
EMAIL_BACKEND = config('EMAIL_BACKEND', default='django.core.mail.backends.console.EmailBackend')
EMAIL_HOST = config('EMAIL_HOST', default='smtp.gmail.com')
EMAIL_PORT = config('EMAIL_PORT', default=587, cast=int)
EMAIL_USE_TLS = config('EMAIL_USE_TLS', default=True, cast=bool)
EMAIL_HOST_USER = config('EMAIL_HOST_USER', default='')
EMAIL_HOST_PASSWORD = config('EMAIL_HOST_PASSWORD', default='')
DEFAULT_FROM_EMAIL = config('EMAIL_HOST_USER', default='smartlearn@cameroon.cm')

# AI
ANTHROPIC_API_KEY = config('ANTHROPIC_API_KEY', default='')

# Flutterwave
FLUTTERWAVE_PUBLIC_KEY = config('FLUTTERWAVE_PUBLIC_KEY', default='')
FLUTTERWAVE_SECRET_KEY = config('FLUTTERWAVE_SECRET_KEY', default='')
FLUTTERWAVE_ENCRYPTION_KEY = config('FLUTTERWAVE_ENCRYPTION_KEY', default='')

# Currency
DEFAULT_CURRENCY = config('DEFAULT_CURRENCY', default='XAF')
CURRENCY_SYMBOL = config('CURRENCY_SYMBOL', default='FCFA')

# Redis / Celery
REDIS_URL = config('REDIS_URL', default='redis://localhost:6379/0')

CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
CELERY_TIMEZONE = 'Africa/Douala'

CHANNEL_LAYERS = {
    'default': {
        # ── InMemoryChannelLayer (default — no Redis needed) ──────────────────
        # Works for development and single-process deployments.
        # Live classes work but are limited to one server process.
        'BACKEND': 'channels.layers.InMemoryChannelLayer',
    }
}

# ── To enable Redis for production (multi-process WebSocket support) ──────────
# Uncomment below and comment out the InMemory block above:
# CHANNEL_LAYERS = {
#     'default': {
#         'BACKEND': 'channels_redis.core.RedisChannelLayer',
#         'CONFIG': {
#             'hosts': [config('REDIS_URL', default='redis://localhost:6379/0')],
#         },
#     }
# }

# Session
SESSION_COOKIE_AGE = 86400  # 24 hours
SESSION_SAVE_EVERY_REQUEST = True
