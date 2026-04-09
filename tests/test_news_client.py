"""
STEP 3: API client tests — verify the GNews client handles success AND failure.

WHY test the API client separately: The client is the boundary between your
     app and the outside world. It handles network errors, timeouts, and
     malformed responses. Testing it in isolation (without views) lets you
     verify each failure mode precisely.

WHY unittest.mock.patch: The @patch decorator temporarily replaces a real
     object with a mock. When the test ends, the original is restored. This
     lets us simulate API responses without making real HTTP calls.
"""
from unittest.mock import patch, MagicMock

import requests

from news.news_client import fetch_top_headlines, search_articles


class TestFetchTopHeadlines:
    """Tests for the fetch_top_headlines function."""

    @patch("news.news_client.requests.get")
    def test_returns_articles_on_success(self, mock_get, mock_articles):
        """
        WHY: The happy path — API returns data, function returns articles.
        We mock requests.get to return a fake response with our test data.
        """
        mock_response = MagicMock()
        mock_response.json.return_value = {"articles": mock_articles}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = fetch_top_headlines()
        assert len(result) == 2
        assert result[0]["title"] == "Python 4.0 Released with Major Performance Improvements"

    @patch("news.news_client.requests.get")
    def test_returns_empty_on_connection_error(self, mock_get):
        """
        WHY: When the GNews server is unreachable (DNS failure, server down),
        requests raises ConnectionError. Our client should catch this and
        return an empty list — NOT let the exception bubble up to the view.
        """
        mock_get.side_effect = requests.ConnectionError("Server unreachable")
        result = fetch_top_headlines()
        assert result == []

    @patch("news.news_client.requests.get")
    def test_returns_empty_on_timeout(self, mock_get):
        """
        WHY: If the API takes longer than 10 seconds, requests raises a
        Timeout exception. This can happen during high traffic or API
        outages. The client should return [] instead of hanging forever.
        """
        mock_get.side_effect = requests.Timeout("Request timed out")
        result = fetch_top_headlines()
        assert result == []

    @patch("news.news_client.requests.get")
    def test_returns_empty_on_http_error(self, mock_get):
        """
        WHY: HTTP 4xx/5xx responses (rate limit exceeded, server error)
        should also result in an empty list. raise_for_status() converts
        bad status codes into HTTPError exceptions.
        """
        mock_response = MagicMock()
        mock_response.raise_for_status.side_effect = requests.HTTPError("429 Too Many Requests")
        mock_get.return_value = mock_response
        result = fetch_top_headlines()
        assert result == []

    @patch("news.news_client.requests.get")
    def test_passes_category_param(self, mock_get):
        """
        WHY: Verify that passing a category adds it to the API request params.
        Without this test, someone could accidentally break category filtering.
        """
        mock_response = MagicMock()
        mock_response.json.return_value = {"articles": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        fetch_top_headlines(category="technology")

        call_kwargs = mock_get.call_args
        assert call_kwargs[1]["params"]["category"] == "technology"


class TestSearchArticles:
    """Tests for the search_articles function."""

    def test_returns_empty_for_empty_query(self):
        """
        WHY: An empty query should return [] immediately WITHOUT making
        an HTTP call. This saves a rate-limited API request and makes
        the behavior predictable.
        """
        result = search_articles("")
        assert result == []

    def test_returns_empty_for_whitespace_query(self):
        """
        WHY: A query of just spaces is effectively empty. We should catch
        this before wasting an API call.
        """
        result = search_articles("   ")
        assert result == []

    @patch("news.news_client.requests.get")
    def test_returns_articles_on_success(self, mock_get, mock_articles):
        """
        WHY: The happy path for search — verify articles are returned
        when the API responds successfully.
        """
        mock_response = MagicMock()
        mock_response.json.return_value = {"articles": mock_articles}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response

        result = search_articles("python")
        assert len(result) == 2

    @patch("news.news_client.requests.get")
    def test_returns_empty_on_error(self, mock_get):
        """
        WHY: Search should handle API failures the same way as headlines —
        return an empty list, not crash.
        """
        mock_get.side_effect = requests.ConnectionError("Server unreachable")
        result = search_articles("python")
        assert result == []
