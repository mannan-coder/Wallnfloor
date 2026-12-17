from django.urls import path
from django.shortcuts import redirect
from core.admin import studio_admin
from core.views import health, ad_config
urlpatterns = [
    path("", lambda request: redirect("studio:index")),
    path("admin/", studio_admin.urls),
    path("health/", health),
    path("api/v1/ad-config/", ad_config),
]
