"""
STEP 1: News app URL routing — maps URLs to view functions.

WHY app_name: This enables URL namespacing. In templates or code, you can
     refer to URLs as "news:home" instead of just "home". This prevents name
     collisions when multiple apps define URLs with the same name.

WHY three separate endpoints: Each endpoint has a single responsibility:
     - /health/ — is the app alive? (for CI and load balancers)
     - /api/headlines/ — get top news (the main feature)
     - /api/search/ — find specific articles (the search feature)
"""
from django.urls import path

from news import views

app_name = "news"

urlpatterns = [
    # WHY /health/ has no /api/ prefix: Health checks are infrastructure,
    # not business logic. Load balancers and monitoring tools expect a
    # simple, memorable path — not buried under /api/v1/health/.
    path("health/", views.health, name="health"),

    # WHY /api/ prefix: These are data endpoints that return JSON. The /api/
    # prefix makes it clear they're machine-readable, not human-readable pages.
    path("api/headlines/", views.headlines, name="headlines"),
    path("api/search/", views.search, name="search"),
]
