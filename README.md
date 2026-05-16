# Home Radar Django Web App

A PythonAnywhere-friendly Django dashboard for an ESP32-WROOM ultrasonic radar. The app accepts the JSON payload from the ESP32 sketch at `/api/data`, stores each radar event in the database, and renders a polished live radar visualization in the browser.

## Features

- `POST /api/data` endpoint matching the ESP32 payload in the provided Arduino sketch.
- SQLite-backed `RadarReading` model for device, timestamp, angle, distance, threshold, status, and detection severity.
- Responsive glassmorphism dashboard with a live canvas radar sweep.
- Polling JSON APIs for recent readings and aggregate stats.
- Django admin support for reviewing stored detections.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>.

## ESP32 API payload

The included ESP32 sketch already sends this shape of JSON:

```json
{
  "device": "ESP32-Door-Radar",
  "timestamp": "2026-05-16 12:30:00",
  "angle": 90,
  "distance_cm": 42.5,
  "threshold_cm": 100,
  "status": "near_door"
}
```

The Django app accepts both `/api/data` and `/api/data/`, so the sketch URL can stay:

```cpp
const char* API_URL = "https://laraibhussain1109.pythonanywhere.com/api/data";
```

## PythonAnywhere deployment notes

1. Upload or clone this project into your PythonAnywhere account.
2. Create a virtualenv and install dependencies with `pip install -r requirements.txt`.
3. In the Web tab, set the WSGI file to import `home_radar.wsgi.application`.
4. Set environment variables if desired:
   - `DJANGO_SECRET_KEY` for production security.
   - `DJANGO_DEBUG=False` for production.
   - `DJANGO_ALLOWED_HOSTS=laraibhussain1109.pythonanywhere.com,.pythonanywhere.com`
5. Run `python manage.py migrate` from a PythonAnywhere Bash console.
6. Reload the web app, then send a test POST to `/api/data`.

## Useful commands

```bash
python manage.py test
python manage.py check
python manage.py createsuperuser
```
