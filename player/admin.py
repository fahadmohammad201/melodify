from django.contrib import admin

from .models import Song


@admin.register(Song)
class SongAdmin(admin.ModelAdmin):
    list_display = ("name", "artist", "duration", "created")
    search_fields = ("name", "artist")
