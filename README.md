# Melodify (Django)

A music player built with only HTML, CSS, Python and Django, without JavaScript.

## How to run

```bash
cd melodify
python -m venv venv
venv\Scripts\activate            # Windows
# source venv/bin/activate       # Mac/Linux
pip install -r requirements.txt

python manage.py makemigrations player
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

1. Go to http://127.0.0.1:8000/admin and log in.
2. Go to **Songs → Add song** and add a song with a name, an mp3 file and a cover image.
3. Go to http://127.0.0.1:8000 and click a song.

## Folders

- `config/`  : settings.py, urls.py (project settings)
- `player/models.py` : Song model (database table)
- `player/views.py`  : picks the current song and sets previous/next
- `player/templates/player/index.html` : page HTML
- `player/static/player/style.css`     : styles
- `media/` : uploaded songs and images are stored here
