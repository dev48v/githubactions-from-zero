"""
STEP 3: View tests — verify each endpoint returns the correct JSON response.

WHY test views: Views are the public interface of your API. If a view returns
     the wrong status code, wrong JSON structure, or crashes on edge cases,
     your users see errors. These tests catch that BEFORE deployment.

WHY Django's test client: It simulates HTTP requests without starting a real
     server. The client sends a request to your view function and returns the
     response — including status code, headers, and body. No network involved,
     so tests run in milliseconds.
"""
import json
from unittest.mock import patch

from django.test import Client


class TestHealthEndpoint:
    """Tests for the /health/ endpoint — the simplest possible test."""

    def test_health_returns_200(self):
        """
        WHY: The health endpoint should ALWAYS return 200 OK. If it doesn't,
        the entire application is broken. This is the first test to write
        because if it fails, nothing else matters.
        """
        client = Client()
        response = client.get("/health/")
        assert response.status_code == 200

    def test_health_returns_ok_status(self):
        """
        WHY: We check the JSON body, not just the status code. A 200 response
        with wrong JSON content would confuse monitoring tools that parse
        the health check response.
        """
        client = Client()
        response = client.get("/health/")
        data = json.loads(response.content)
        assert data == {"status": "ok"}


class TestHeadlinesEndpoint:
    """Tests for the /api/headlines/ endpoint — mocking the external API."""

    @patch("news.views.fetch_top_headlines")
    def test_headlines_returns_articles(self, mock_fetch, mock_articles):
        """
        WHY: We mock fetch_top_headlines to return our fake articles. This
        tests that the VIEW correctly wraps the articles in a JSON response
        with the right structure — without calling the real GNews API.

        WHY @patch("news.views.fetch_top_headlines"): We patch where the
        function is USED (news.views), not where it's DEFINED (news.news_client).
        This is a common pytest/mock gotcha — if you patch the wrong location,
        the real function still runs.
        """
        mock_fetch.return_value = mock_articles
        client = Client()
        response = client.get("/api/headlines/")
        assert response.status_code == 200
        data = json.loads(response.content)
        assert "articles" in data
        assert len(data["articles"]) == 2

    @patch("news.views.fetch_top_headlines")
    def test_headlines_passes_category(self, mock_fetch):
        """
        WHY: Verify the view reads the ?category= query parameter and passes
        it to the API client. Without this test, someone could accidentally
        remove the category param handling and break filtering.
        """
        mock_fetch.return_value = []
        client = Client()
        client.get("/api/headlines/?category=technology")
        mock_fetch.assert_called_once_with(category="technology")

    @patch("news.views.fetch_top_headlines")
    def test_headlines_returns_empty_on_api_failure(self, mock_fetch):
        """
        WHY: This tests graceful degradation. When the API is down, the view
        should return an empty articles list — not crash with a 500 error.
        CI should verify error handling, not just happy paths.
        """
        mock_fetch.return_value = []
        client = Client()
        response = client.get("/api/headlines/")
        data = json.loads(response.content)
        assert data["articles"] == []


class TestSearchEndpoint:
    """Tests for the /api/search/ endpoint — verifying query handling."""

    @patch("news.views.search_articles")
    def test_search_returns_results(self, mock_search, mock_articles):
        """
        WHY: Verify the search endpoint returns articles AND echoes back
        the query string. Both pieces of data are part of the API contract.
        """
        mock_search.return_value = mock_articles
        client = Client()
        response = client.get("/api/search/?q=python")
        data = json.loads(response.content)
        assert data["query"] == "python"
        assert len(data["articles"]) == 2

    def test_search_without_query_returns_empty(self):
        """
        WHY: When no query is provided, the endpoint should return an empty
        result — not crash or return all articles. This tests the edge case
        of a user hitting /api/search/ without any parameters.
        """
        client = Client()
        response = client.get("/api/search/")
        data = json.loads(response.content)
        assert data["articles"] == []
        assert data["query"] == ""

    @patch("news.views.search_articles")
    def test_search_strips_whitespace(self, mock_search):
        """
        WHY: Users might accidentally include spaces in their query
        (e.g., "  python  "). The view should strip whitespace before
        searching. This test verifies that behavior.
        """
        mock_search.return_value = []
        client = Client()
        client.get("/api/search/?q=+python+")
        mock_search.assert_called_once_with("python")
