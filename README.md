# Melodify (Django)

JavaScript ছাড়া শুধু HTML, CSS, Python ও Django দিয়ে বানানো মিউজিক প্লেয়ার।

## চালানোর ধাপ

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

1. http://127.0.0.1:8000/admin এ গিয়ে লগইন করো।
2. **Songs → Add song** এ গিয়ে নাম, mp3 ফাইল ও cover ছবি দিয়ে গান যোগ করো।
3. http://127.0.0.1:8000 এ গিয়ে গানে ক্লিক করো।

## ফোল্ডার

- `config/`  : settings.py, urls.py (প্রজেক্টের সেটিংস)
- `player/models.py` : Song মডেল (ডেটাবেসের টেবিল)
- `player/views.py`  : গান বেছে নেওয়া, previous/next ঠিক করা
- `player/templates/player/index.html` : পেজের HTML
- `player/static/player/style.css`     : ডিজাইন
- `media/` : আপলোড করা গান ও ছবি এখানে জমা হয়
