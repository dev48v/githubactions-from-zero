"""
STEP 1: Django settings — the central configuration for the entire project.

WHY a JSON API instead of templates: Day 8 used Django templates + WhiteNoise +
     static files for a full server-rendered app. Here we use a JSON API because
     it's simpler to test in CI — you just check JSON responses, no HTML parsing
     needed. This keeps the focus on GitHub Actions, not Django templating.

WHY minimal settings: We only install what we need. No auth, no admin, no sessions,
     no staticfiles. A lean app means fewer things that can break in CI, and fewer
     dependencies to install on the runner.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

# WHY: load_dotenv reads the .env file and sets variables in os.environ.
# This keeps secrets out of code — your API key lives in .env (gitignored),
# not in settings.py (committed). In CI, we set env vars directly in the
# workflow YAML instead of using a .env file.
load_dotenv()

# WHY: BASE_DIR points to the project root (one level up from config/).
# All file paths in settings are relative to this, so the project works
# regardless of where it's cloned on disk.
BASE_DIR = Path(__file__).resolve().parent.parent

# WHY: SECRET_KEY is used by Django for cryptographic signing (CSRF tokens,
# sessions, password reset links). In production, this MUST be a long random
# string stored in an environment variable. The fallback here is only for
# local development — CI sets its own value in the workflow YAML.
SECRET_KEY = os.getenv(
    "SECRET_KEY",
    "django-insecure-dev-only-change-this-in-production"
)

# WHY: DEBUG=True shows detailed error pages. In production (and CI), set
# DEBUG=False so errors don't leak internal details to users.
DEBUG = os.getenv("DEBUG", "True").lower() in ("true", "1", "yes")

# WHY: ALLOWED_HOSTS is a security feature. Django rejects requests with
# a Host header that doesn't match this list. This prevents HTTP Host header
# attacks. In CI, we set it to "localhost". In production, set it to your domain.
ALLOWED_HOSTS = os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

# WHY: We only install the apps we actually use:
# - contenttypes: Required by Django's internal machinery
# - news: Our custom app with the API endpoints
# No auth, admin, sessions, or staticfiles — this is a pure JSON API.
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "news",
]

# WHY: Minimal middleware stack. SecurityMiddleware adds security headers
# (X-Content-Type-Options, etc.). CommonMiddleware handles URL normalization
# (trailing slashes, redirects). No session, auth, or CSRF middleware because
# our JSON API doesn't use any of those features.
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"

# WHY: We still need a DATABASES setting even though we don't use a database.
# Django requires it internally. Using SQLite with an in-memory database
# (:memory:) means no files are created on disk and no migrations are needed.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# WHY: WSGI_APPLICATION tells Django which WSGI app to use when running
# with a production server like gunicorn. The path points to the `application`
# object in config/wsgi.py.
WSGI_APPLICATION = "config.wsgi.application"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# WHY: The GNews API key is loaded from environment variables. In development,
# it comes from .env. In CI, tests mock the API client so no real key is needed —
# we set GNEWS_API_KEY=fake-key-for-testing in the workflow YAML. In production,
# it's set in the hosting platform's environment variables (e.g., Render dashboard).
GNEWS_API_KEY = os.getenv("GNEWS_API_KEY", "")
