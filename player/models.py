from django.db import models


class Song(models.Model):
    name = models.CharField("গানের নাম", max_length=200)
    artist = models.CharField("শিল্পী", max_length=200, blank=True)
    audio = models.FileField("অডিও ফাইল (mp3)", upload_to="songs/")
    cover = models.ImageField("cover ছবি", upload_to="covers/", blank=True)
    duration = models.CharField(
        "সময়", max_length=8, blank=True, help_text="যেমন: 03:45 (না দিলেও চলবে)"
    )
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return self.name
