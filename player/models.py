from django.db import models


class Song(models.Model):
    name = models.CharField("Song name", max_length=200)
    artist = models.CharField("Artist", max_length=200, blank=True)
    audio = models.FileField("Audio file (mp3)", upload_to="songs/")
    cover = models.ImageField("Cover image", upload_to="covers/", blank=True)
    duration = models.CharField(
        "Duration", max_length=8, blank=True, help_text="e.g. 03:45 (optional)"
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name
