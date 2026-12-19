from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path

from player.views import serve_media

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("player.urls")),
]

# development-এ আপলোড করা ফাইল (mp3, ছবি) সার্ভ করার জন্য
# (Range সমর্থন আছে, তাই গান আগানো-পিছানো যায়)
if settings.DEBUG:
    urlpatterns += [re_path(r"^media/(?P<path>.*)$", serve_media)]
