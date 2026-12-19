from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path

from player.views import serve_media

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("player.urls")),
]

# Serve uploaded media in development, with Range support so audio seeking works
if settings.DEBUG:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve_media)]
