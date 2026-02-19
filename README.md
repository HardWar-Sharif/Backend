## HardWar Backend

Django + DRF backend for the HardWar project.

### Tech

- Django 5 / Django REST Framework
- PostgreSQL
- JWT auth via `djangorestframework-simplejwt`
- Gunicorn + WhiteNoise (static files)

### Requirements

- Python 3.12+
- PostgreSQL

### Configuration

First, use the .env.example to create a proper .env file in the root of the project.

### Local development

```linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API is served at `http://127.0.0.1:8000/`.

### Docker

The provided `Dockerfile` runs `collectstatic`, applies migrations, then starts Gunicorn.

```powershell
docker build -t hardwar-backend .
docker run -p 8000:8000 --env-file .env hardwar-backend
```

Note: you still need a reachable PostgreSQL instance (set `POSTGRES_HOST` accordingly).

### API routes

Base paths (see `hardwarbackend/urls.py`):

- `/api/users/`
- `/api/teams/`
- `/api/payment/`
- `/api/questions/`

### Authentication

JWT access tokens are returned by:

- `POST /api/users/signup/`
- `POST /api/users/login/`

Requests that require auth expect the `Authorization` header using the configured JWT prefix:

```
Authorization: auth <access_token>
```
