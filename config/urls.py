"""
STEP 1: Root URL configuration — the top-level URL router for the project.

WHY: Django uses URL configuration to map URLs to view functions. This root
     urlconf delegates ALL URLs to the news app. The health check endpoint
     is defined in the news app's urls.py alongside the API endpoints.

WHY include("news.urls"): Instead of defining all URLs here, we delegate to
     the news app's own urls.py. This keeps URL definitions close to the views
     they route to — a Django best practice for maintainability.
"""
from django.urls import include, path

urlpatterns = [
    # WHY: All URLs are handled by the news app. In a larger project, you'd
    # have multiple apps with different URL prefixes (e.g., path("api/v2/", ...)).
    # For this project, one app handles everything at the root level.
    path("", include("news.urls")),
]
