from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from player.models import Song

AUDIO_EXT = {".mp3", ".wav", ".ogg", ".m4a"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp"}


class Command(BaseCommand):
    help = "media/songs ফোল্ডারের গানগুলো স্ক্যান করে ডেটাবেসে যোগ করে"

    def handle(self, *args, **options):
        songs_dir = Path(settings.MEDIA_ROOT) / "songs"
        covers_dir = Path(settings.MEDIA_ROOT) / "covers"

        if not songs_dir.exists():
            self.stdout.write(self.style.ERROR(f"ফোল্ডার পাওয়া যায়নি: {songs_dir}"))
            return

        # cover: গানের ফাইলের নামের সাথে একই নামের ছবি (যেমন dehokhan.mp3 -> dehokhan.jpg)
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
            self.stdout.write(f"যোগ হয়েছে: {f.name}")

        self.stdout.write(self.style.SUCCESS(f"মোট {added}টি নতুন গান যোগ হয়েছে।"))
