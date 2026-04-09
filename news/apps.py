"""
STEP 1: App configuration — tells Django about our news app.

WHY: Every Django app needs an AppConfig class. Django uses it to discover
     the app, register it in the app registry, and configure app-specific
     settings. The name must match the app's Python module path.
"""
from django.apps import AppConfig


class NewsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "news"
    verbose_name = "News API"
