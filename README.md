Quick Room – Local Internship-Ready Setup (Windows)

Overview
This is a Django 3 project for a hotel room booking site, prepared for easy local running without any cloud deployment.

Prerequisites
- Python 3.8–3.11 installed and on PATH
- PowerShell (Windows)

1) Create and activate a virtual environment
```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
```

2) Install dependencies
```powershell
pip install -r requirements.txt
```

3) Configure environment variables
Create a file named `.env` in `main/` (same folder as `manage.py`) with content like:
```env
DJANGO_SECRET_KEY=change-this-in-your-local-env
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
# DJANGO_CSRF_TRUSTED_ORIGINS=http://localhost:8000
```

4) Apply migrations and create a superuser
```powershell
cd main
python manage.py migrate
python manage.py createsuperuser
```

5) Run the development server
```powershell
python manage.py runserver
```
App will be available at http://127.0.0.1:8000

Admin
- Visit http://127.0.0.1:8000/admin and login with the superuser you created.

Media and static
- User-uploaded images are stored under `main/media/`.
- Static files are served in development from app and `templates` locations. Optional: run `python manage.py collectstatic` to gather into `main/staticfiles/`.

What’s included/improved
- Environment-based settings via python-dotenv (`main/hotel/settings.py`).
- Safer auth checks and a small bug fix in `edit_room` view.
- Custom 404 handler wired.
- Credentials removed from `django.txt`.

Common commands
```powershell
# From project root
.\\.venv\\Scripts\\Activate.ps1
cd main

# DB
python manage.py makemigrations
python manage.py migrate

# Superuser
python manage.py createsuperuser

# Run
python manage.py runserver
```

Notes
- This setup is for local development only. Do not commit your real `.env` file.

