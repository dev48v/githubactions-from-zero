"""
STEP 1: WSGI configuration — the production entry point for the application.

WHY: WSGI (Web Server Gateway Interface) is the standard interface between
     Python web applications and web servers. When you run `gunicorn config.wsgi`,
     gunicorn imports this file and calls the `application` object to handle
     incoming HTTP requests.

WHY not just use runserver: Django's built-in runserver is single-threaded and
     not designed for production traffic. Gunicorn spawns multiple worker processes
     to handle concurrent requests — essential for a real deployment.
"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# WHY: get_wsgi_application() returns a callable that gunicorn (or any WSGI
# server) uses to process each HTTP request. It initializes Django's app
# registry, loads settings, and sets up middleware — all before the first
# request arrives.
application = get_wsgi_application()
