# Wingz Ride API

Django REST Framework API for managing rides, users, and ride events.

## Setup

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
uv run python manage.py runserver
```

Default admin login: `admin@admin.com` / `admin`

## API docs

With the server running:

| URL | Description |
|-----|-------------|
| http://localhost:8000/api/docs/ | Swagger UI |
| http://localhost:8000/api/redoc/ | ReDoc |

In Swagger UI, click **Authorize** and enter `Token <your-token>` (include the `Token` prefix). 
The token can be found here: http://localhost:8000/admin/authtoken/tokenproxy/

## Notes

Sqlite is used as database for easier setup of the project. 
An sqlite file is already included for testing with mock data
