import mimetypes
import os
import re

from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.db.models import Q
from django.http import Http404, HttpResponse, StreamingHttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils._os import safe_join

from .models import Song


def home(request):
    search = request.GET.get("q","").strip()
    songs = Song.objects.all()
    list_params={}
    if search:
        songs = songs.filter(Q(name__icontains=search)|Q(artist__icontains=search))
        list_params["q"]=search
    song_id = request.GET.get("song","")
    current = None
    if song_id.isdigit():
        current = get_object_or_404(Song, id=song_id)

    songs = list(songs)
    if current is None and songs:
        current = songs[0]

    prev_song = next_song = None
    if current in songs:
        index = songs.index(current)
        prev_song = songs[index-1]
        next_song = songs[(index+1)%len(songs)]

    return render(request, "player/index.html",{
        "songs":songs,
        "current": current,
        "prev_song":prev_song,
        "next_song":next_song,
        "autoplay":bool(song_id),
        "q":search,
        "list_qs":urlencode(list_params),
    })

def signup(request):
    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.username}!")
        return redirect("home")
    return render(request,"registration/signup.html",{"form":form})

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