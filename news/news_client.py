"""
STEP 1: GNews API client — handles all communication with the external news API.

WHY a separate module: Isolating API calls in their own module makes the code
     easier to test. In CI, we mock THIS module instead of mocking the HTTP library
     directly in every test file. One mock point, many test files.

WHY GNews: It's a free news API (100 requests/day on the free tier) that returns
     real headlines. Perfect for a learning project — real data, no cost.
"""
import requests
from django.conf import settings

# WHY: The base URL is a constant so we don't repeat it in every function.
# If GNews ever changes their API URL, we update ONE line, not multiple.
GNEWS_BASE_URL = "https://gnews.io/api/v4"

# WHY: Valid categories are defined as a constant so views can validate
# user input against this list. Invalid categories get rejected before
# making an API call — fail fast, don't waste a rate-limited request.
CATEGORIES = [
    "general", "world", "nation", "business", "technology",
    "entertainment", "sports", "science", "health",
]


def fetch_top_headlines(category=None, max_results=10):
    """
    Fetch top headlines from GNews API.

    WHY we return [] on error instead of raising: A CI pipeline should test
    that the app handles API failures gracefully. If this function raised
    exceptions, every caller would need try/except. By returning an empty
    list, the views can render a "no articles found" state without crashing.
    This is called the Null Object pattern.
    """
    try:
        params = {
            "token": settings.GNEWS_API_KEY,
            "lang": "en",
            "max": max_results,
        }

        if category and category in CATEGORIES:
            params["category"] = category

        response = requests.get(
            f"{GNEWS_BASE_URL}/top-headlines",
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("articles", [])

    except requests.RequestException:
        # WHY: We catch the base RequestException class, which covers:
        # - ConnectionError (server unreachable)
        # - Timeout (server too slow)
        # - HTTPError (4xx/5xx status codes)
        # In CI, tests verify this returns [] instead of crashing.
        return []


def search_articles(query, max_results=10):
    """
    Search for articles matching a query string.

    WHY we validate the query before making the API call: An empty query
    would return garbage results from the API. By returning [] immediately,
    we save an API request (important with the 100/day rate limit) and
    make the behavior predictable for tests.
    """
    if not query or not query.strip():
        return []

    try:
        params = {
            "q": query,
            "token": settings.GNEWS_API_KEY,
            "lang": "en",
            "max": max_results,
        }

        response = requests.get(
            f"{GNEWS_BASE_URL}/search",
            params=params,
            timeout=10,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("articles", [])

    except requests.RequestException:
        return []
