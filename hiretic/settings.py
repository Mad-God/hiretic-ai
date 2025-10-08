"""
Django settings for the Hiretic project.

This file contains configuration for the Django application, including
installed apps, middleware, database setup, static/media handling,
and environment-specific settings.

⚠️ SECURITY NOTE:
Sensitive values (like SECRET_KEY, DEBUG, and ALLOWED_HOSTS) should be
moved to environment variables using a .env file and python-dotenv or
django-environ to ensure security in production.
"""

from pathlib import Path
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ------------------------------------------------------------------------------
# BASE CONFIGURATION
# ------------------------------------------------------------------------------

#: Base directory for the project (root folder)
BASE_DIR = Path(__file__).resolve().parent.parent


# ------------------------------------------------------------------------------
# SECURITY SETTINGS
# ------------------------------------------------------------------------------

#: ⚠️ Move this to .env for security
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")

#: ⚠️ Move to .env — set DEBUG=False in production
DEBUG = os.getenv("DJANGO_DEBUG", "True").lower() == "true"

#: ⚠️ Move to .env — specify production domains
ALLOWED_HOSTS = os.getenv(
    "DJANGO_ALLOWED_HOSTS", ""
).split(",")

#: Domains trusted for CSRF protection
CSRF_TRUSTED_ORIGINS = [
    "https://03a0c87ca9d3.ngrok-free.app",
    "https://28cfd67a599c.ngrok-free.app",
]


# ------------------------------------------------------------------------------
# APPLICATION CONFIGURATION
# ------------------------------------------------------------------------------

INSTALLED_APPS = [
    # Default Django apps
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',

    # Third-party apps
    'rest_framework',
    'corsheaders',
    # "crispy_forms",
    # "crispy_bootstrap5",

    # Local apps
    'accounts',
    'career',
    'jobs',
]


# ------------------------------------------------------------------------------
# MIDDLEWARE CONFIGURATION
# ------------------------------------------------------------------------------

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',  # Enables Cross-Origin Resource Sharing
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]


# ------------------------------------------------------------------------------
# URLS & WSGI
# ------------------------------------------------------------------------------

ROOT_URLCONF = 'hiretic.urls'

WSGI_APPLICATION = 'hiretic.wsgi.application'


# ------------------------------------------------------------------------------
# TEMPLATES CONFIGURATION
# ------------------------------------------------------------------------------

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],  # Project-level template directory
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


# ------------------------------------------------------------------------------
# DATABASE CONFIGURATION
# ------------------------------------------------------------------------------

#: ⚠️ In production, replace SQLite with PostgreSQL or MySQL and move credentials to .env
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',  # Default lightweight DB
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}


# ------------------------------------------------------------------------------
# PASSWORD VALIDATION
# ------------------------------------------------------------------------------

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]


# ------------------------------------------------------------------------------
# INTERNATIONALIZATION
# ------------------------------------------------------------------------------

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True


# ------------------------------------------------------------------------------
# STATIC & MEDIA FILES
# ------------------------------------------------------------------------------

#: URL prefix for static files
STATIC_URL = 'static/'
#: Directory where collected static files will be stored
STATIC_ROOT = BASE_DIR / 'staticfiles'
#: Directories for project-level static assets
STATICFILES_DIRS = [BASE_DIR / 'static']

#: URL prefix for uploaded media files
MEDIA_URL = '/media/'
#: Directory to store user-uploaded files
MEDIA_ROOT = BASE_DIR / 'media'


# ------------------------------------------------------------------------------
# DJANGO SETTINGS
# ------------------------------------------------------------------------------

#: Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

#: Custom user model
AUTH_USER_MODEL = 'accounts.User'


# ------------------------------------------------------------------------------
# REST FRAMEWORK CONFIGURATION
# ------------------------------------------------------------------------------

CORS_ALLOW_ALL_ORIGINS = True  # ⚠️ In production, restrict to trusted domains

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.SessionAuthentication',
        'rest_framework.authentication.BasicAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
CRISPY_ALLOWED_TEMPLATE_PACKS = "bootstrap5"
CRISPY_TEMPLATE_PACK = "bootstrap5"

# ------------------------------------------------------------------------------
# EMAIL CONFIGURATION
# ------------------------------------------------------------------------------

#: ⚠️ Move to .env and use a real backend in production (e.g. SMTP)
EMAIL_BACKEND = os.getenv(
    "DJANGO_EMAIL_BACKEND",
    "django.core.mail.backends.console.EmailBackend"
)
DEFAULT_FROM_EMAIL = os.getenv("DJANGO_DEFAULT_FROM_EMAIL", )
