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

## Raw SQL — trips longer than 1 hour by month and driver

```sql
SELECT
    strftime('%Y-%m', dropoff.created_at) AS month,
    driver.first_name || ' ' || substr(driver.last_name, 1, 1) AS driver,
    COUNT(DISTINCT ride.id_ride) AS trip_count
FROM rides_ride ride
JOIN rides_user driver ON driver.id_user = ride.id_driver
JOIN rides_rideevent pickup
    ON pickup.id_ride = ride.id_ride
    AND pickup.description = 'Status changed to pickup'
JOIN rides_rideevent dropoff
    ON dropoff.id_ride = ride.id_ride
    AND dropoff.description = 'Status changed to dropoff'
WHERE (julianday(dropoff.created_at) - julianday(pickup.created_at)) * 24 > 1
GROUP BY month, driver
ORDER BY month, driver;
```

## Notes

Sqlite is used as database for easier setup of the project. 
An sqlite file is already included for testing with mock data
