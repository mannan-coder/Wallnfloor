from django.urls import path
from core.native_preview import preview
urlpatterns = [path('',preview),path('<path:filename>',preview)]
