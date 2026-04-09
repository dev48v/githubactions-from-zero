"""
STEP 1: Views — the request handlers that return JSON responses.

WHY JSON instead of HTML templates: This project focuses on GitHub Actions CI/CD,
     not Django templating (that was Day 8). JSON responses are trivially testable —
     you parse the response, check keys and values. No HTML parsing, no template
     rendering, no static files to collect. This keeps CI fast and focused.

WHY function-based views: They're the simplest Django view type. Each function
     takes a request, does something, returns a response. No class hierarchy to
     understand. Perfect for a beginner project.
"""
from django.http import JsonResponse

from news.news_client import fetch_top_headlines, search_articles


def health(request):
    """
    Health check endpoint — returns {"status": "ok"}.

    WHY: Every production API needs a health endpoint. Load balancers (like
    Render's) call this to verify the app is alive. Monitoring tools use it
    to alert you when something breaks. CI uses it as a smoke test — if this
    endpoint doesn't return 200, the entire app is broken.
    """
    return JsonResponse({"status": "ok"})


def headlines(request):
    """
    Top headlines endpoint — returns articles from GNews API.

    WHY we accept an optional ?category= param: It lets the API consumer
    filter headlines by topic. The param is optional — if omitted, GNews
    returns general headlines. This mirrors how real APIs work.
    """
    category = request.GET.get("category")
    articles = fetch_top_headlines(category=category)
    return JsonResponse({"articles": articles})


def search(request):
    """
    Search endpoint — returns articles matching a query string.

    WHY we return the query in the response: The consumer needs to know
    what they searched for (useful for displaying "Results for: python"
    in a UI). Including it in the response avoids the consumer having to
    track the query separately.
    """
    query = request.GET.get("q", "").strip()
    articles = search_articles(query) if query else []
    return JsonResponse({"articles": articles, "query": query})
