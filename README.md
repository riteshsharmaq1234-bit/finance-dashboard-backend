# Finance Dashboard Backend

A Django + Django REST Framework backend for managing financial records with role-based access control and a dashboard API.

## Features

- Custom `User` model with roles: `admin`, `analyst`, `viewer`.
- CRUD for financial records (amount, type, category, date, notes, created_by).
- Dashboard endpoint `/api/dashboard/` summarizing income, expense, and net balance.
- Role-based permissions: admin (full), analyst (read + dashboard), viewer (read-only).
- Filtering via query params: `type`, `category`, `date`, `date_from`, `date_to`.
- Basic pagination.

## Requirements

- Python 3.10+
- SQLite (default)

## Setup

1. Create a virtual environment and activate it:

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

2. Install requirements:

```bash
pip install -r requirements.txt
```

3. Run migrations and create a superuser:

```bash
python manage.py migrate
python manage.py createsuperuser
```

4. Run the development server:

```bash
python manage.py runserver
```

## API Endpoints (examples)

- `POST /api/users/` - Create user (admin only)
- `GET /api/users/` - List users (admin only)
- `GET /api/records/` - List records (authenticated)
- `POST /api/records/` - Create record (admin only)
- `PUT/PATCH /api/records/{id}/` - Update record (admin only)
- `DELETE /api/records/{id}/` - Delete record (admin only)
- `GET /api/dashboard/` - Dashboard summary (admin + analyst)

### JWT Authentication

The project supports JWT auth via `djangorestframework-simplejwt`.

- Obtain token (access + refresh): `POST /api/token/` with JSON `{"username":"...","password":"..."}`
- Refresh access token: `POST /api/token/refresh/` with JSON `{"refresh":"<refresh_token>"}`

Example using `curl`:

```bash
curl -X POST -H "Content-Type: application/json" -d '{"username":"admin","password":"secret"}' http://127.0.0.1:8000/api/token/
# returns access and refresh tokens; use access in Authorization header:
curl -H "Authorization: Bearer <access_token>" http://127.0.0.1:8000/api/records/
```

Filtering:

- `/api/records/?type=income`
- `/api/records/?category=Sales`
- `/api/records/?date=2026-01-01`
- `/api/records/?date_from=2026-01-01&date_to=2026-01-31`

## Notes

- All API routes are prefixed with `/api/`.
- Authentication is required for all endpoints by default. Use the Django admin to create users or `createsuperuser`.
