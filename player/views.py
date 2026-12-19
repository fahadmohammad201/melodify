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

    # Wrap around at both ends of the list
    index = songs.index(current)
    prev_song = songs[index - 1]
    next_song = songs[(index + 1) % len(songs)]

    context = {
        "songs": songs,
        "current": current,
        "prev_song": prev_song,
        "next_song": next_song,
        # Autoplay only after a song is picked, not on the first page load
        "autoplay": bool(song_id),
    }
    return render(request, "player/index.html", context)


# Django's built-in media server ignores Range requests, so seeking in the
# audio player doesn't work. serve_media adds Range support.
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
        raise Http404("File not found")
    if not os.path.isfile(full_path):
        raise Http404("File not found")

    size = os.path.getsize(full_path)
    content_type = mimetypes.guess_type(full_path)[0] or "application/octet-stream"

    start, end, status = 0, size - 1, 200
    match = RANGE_RE.match(request.headers.get("Range", ""))
    if match:
        first, last = match.groups()
        if first == "" and last != "":  # e.g. bytes=-500 (last 500 bytes)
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