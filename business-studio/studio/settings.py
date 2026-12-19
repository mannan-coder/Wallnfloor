"""Local development by default. Production configuration fails closed."""
import os
from pathlib import Path
from django.core.exceptions import ImproperlyConfigured
BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.getenv("STUDIO_DEBUG", "1") == "1"
SECRET_KEY = os.getenv("STUDIO_SECRET_KEY", "")
if not SECRET_KEY:
    if not DEBUG: raise ImproperlyConfigured("STUDIO_SECRET_KEY required")
    SECRET_KEY = "development-only-insecure-do-not-deploy"
ALLOWED_HOSTS = [v.strip() for v in os.getenv("STUDIO_ALLOWED_HOSTS","localhost,127.0.0.1").split(",") if v.strip()]
INSTALLED_APPS = ["django.contrib.admin","django.contrib.auth","django.contrib.contenttypes","django.contrib.sessions","django.contrib.messages","django.contrib.staticfiles","core"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware","django.contrib.sessions.middleware.SessionMiddleware","django.middleware.common.CommonMiddleware","django.middleware.csrf.CsrfViewMiddleware","django.contrib.auth.middleware.AuthenticationMiddleware","django.contrib.messages.middleware.MessageMiddleware","django.middleware.clickjacking.XFrameOptionsMiddleware"]
ROOT_URLCONF = "studio.urls"
TEMPLATES = [{"BACKEND":"django.template.backends.django.DjangoTemplates","DIRS":[BASE_DIR/"templates"],"APP_DIRS":True,"OPTIONS":{"context_processors":["django.template.context_processors.request","django.contrib.auth.context_processors.auth","django.contrib.messages.context_processors.messages"]}}]
WSGI_APPLICATION = "studio.wsgi.application"
if os.getenv("STUDIO_DB_HOST"):
    DATABASES = {"default":{"ENGINE":"django.db.backends.postgresql","NAME":os.getenv("STUDIO_DB_NAME","wallnfloor"),"USER":os.getenv("STUDIO_DB_USER","wallnfloor"),"PASSWORD":os.environ["STUDIO_DB_PASSWORD"],"HOST":os.environ["STUDIO_DB_HOST"],"PORT":os.getenv("STUDIO_DB_PORT","5432")}}
else:
    if not DEBUG: raise ImproperlyConfigured("PostgreSQL required in production")
    DATABASES = {"default":{"ENGINE":"django.db.backends.sqlite3","NAME":BASE_DIR/"db.sqlite3"}}
AUTH_PASSWORD_VALIDATORS = [{"NAME":"django.contrib.auth.password_validation."+name} for name in ("UserAttributeSimilarityValidator","MinimumLengthValidator","CommonPasswordValidator","NumericPasswordValidator")]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Karachi"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR/"collected-static"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
X_FRAME_OPTIONS = "DENY"
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_AGE = 28800
CSRF_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 86400 if not DEBUG else 0

# Private editorial files; never serve MEDIA_ROOT as an unrestricted URL.
MEDIA_ROOT = BASE_DIR / "uploads"
STUDIO_SITE_ROOT = BASE_DIR.parent

STUDIO_RELEASE_ROOT = os.getenv("STUDIO_RELEASE_ROOT", "")
