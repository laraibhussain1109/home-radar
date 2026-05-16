"""WSGI config for the Home Radar project."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "home_radar.settings")

application = get_wsgi_application()
