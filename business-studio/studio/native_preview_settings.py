"""Isolated, loopback-only preview. Never use this settings module in production."""
from .settings import *  # noqa
DEBUG = False
ROOT_URLCONF = 'studio.native_preview_urls'
ALLOWED_HOSTS = ['127.0.0.1','localhost','[::1]']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware',
              'django.middleware.common.CommonMiddleware',
              'django.middleware.clickjacking.XFrameOptionsMiddleware']
SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
