#!/usr/bin/env python
"""
STEP 1: Django's command-line utility — the entry point for all management commands.

WHY: Every Django project needs manage.py. It's how you run the development server
     (runserver), apply migrations, create apps, and run system checks. In CI, we use
     `python manage.py check` to verify the project configuration is valid.

WHY os.environ.setdefault: This tells Django which settings file to use. We set it
     here so EVERY management command automatically picks up our config — you don't
     need to pass --settings every time.
"""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
