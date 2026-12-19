import mimetypes
import os
import re

from django.conf import settings
from django.http import Http404, HttpResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, render
from django.utils._os import safe_join

from .models import Song


def home(request):
    songs = list(Song.objects.all())

    if not songs:
        return render(request, "player/index.html", {"songs": []})

    song_id = request.GET.get("song")
    if song_id and song_id.isdigit():
        current = get_object_or_404(Song, id=int(song_id))
    else:
        current = songs[0]

    # তালিকার শেষে গেলে আবার শুরুতে ফিরে আসে
    index = songs.index(current)
    prev_song = songs[index - 1]
    next_song = songs[(index + 1) % len(songs)]

    context = {
        "songs": songs,
        "current": current,
        "prev_song": prev_song,
        "next_song": next_song,
        # গান বেছে নেওয়ার পর স্বয়ংক্রিয়ভাবে বাজবে, প্রথমবার পেজ খুললে নয়
        "autoplay": bool(song_id),
    }
    return render(request, "player/index.html", context)


# ---------- Range সমর্থন করা media সার্ভার ----------
# Django-র সাধারণ media সার্ভার Range request বোঝে না, তাই প্রগ্রেসবারে
# গান আগানো-পিছানো যায় না। এই view সেই সমস্যা মেটায়।
RANGE_RE = re.compile(r"bytes\s*=\s*(\d*)\s*-\s*(\d*)", re.I)


def _file_iterator(path, offset, length, chunk=64 * 1024):
    with open(path, "rb") as f:
        f.seek(offset)
        remaining = length
        while remaining > 0:
            data = f.read(min(chunk, remaining))
            if not data:
                break
            remaining -= len(data)
            yield data


def serve_media(request, path):
    try:
        full_path = safe_join(settings.MEDIA_ROOT, path)
    except Exception:
        raise Http404("ফাইল পাওয়া যায়নি")
    if not os.path.isfile(full_path):
        raise Http404("ফাইল পাওয়া যায়নি")

    size = os.path.getsize(full_path)
    content_type = mimetypes.guess_type(full_path)[0] or "application/octet-stream"

    start, end, status = 0, size - 1, 200
    match = RANGE_RE.match(request.headers.get("Range", ""))
    if match:
        first, last = match.groups()
        if first == "" and last != "":      # যেমন bytes=-500 (শেষের ৫০০ বাইট)
            start = max(size - int(last), 0)
        else:
            if first:
                start = int(first)
            if last:
                end = min(int(last), size - 1)
        if start > end or start >= size:
            response = HttpResponse(status=416)
            response["Content-Range"] = f"bytes */{size}"
            return response
        status = 206

    length = end - start + 1
    response = StreamingHttpResponse(
        _file_iterator(full_path, start, length),
        status=status,
        content_type=content_type,
    )
    response["Content-Length"] = str(length)
    response["Accept-Ranges"] = "bytes"
    if status == 206:
        response["Content-Range"] = f"bytes {start}-{end}/{size}"
    return response