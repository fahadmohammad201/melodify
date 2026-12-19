from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from player.models import Song

AUDIO_EXT = {".mp3", ".wav", ".ogg", ".m4a"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}


class Command(BaseCommand):
    help = "Scan the media/songs folder and add new songs to the database"

    def handle(self, *args, **options):
        songs_dir = Path(settings.MEDIA_ROOT) / "songs"
        covers_dir = Path(settings.MEDIA_ROOT) / "covers"

        if not songs_dir.exists():
            self.stdout.write(self.style.ERROR(f"Folder not found: {songs_dir}"))
            return

        # A cover is an image with the same name as the song file (e.g. dehokhan.mp3 -> dehokhan.jpg)
        covers = {}
        if covers_dir.exists():
            for f in covers_dir.iterdir():
                if f.suffix.lower() in IMAGE_EXT:
                    covers[f.stem.lower()] = f.name

        added = 0
        for f in sorted(songs_dir.iterdir(), key=lambda p: p.name.lower()):
            if f.suffix.lower() not in AUDIO_EXT:
                continue

            audio_path = f"songs/{f.name}"
            if Song.objects.filter(audio=audio_path).exists():
                continue

            cover_name = covers.get(f.stem.lower())
            Song.objects.create(
                name=f.stem.replace("_", " ").replace("-", " ").strip(),
                audio=audio_path,
                cover=f"covers/{cover_name}" if cover_name else "",
            )
            added += 1
            self.stdout.write(f"Added: {f.name}")

        self.stdout.write(self.style.SUCCESS(f"Added {added} new song(s) in total."))
