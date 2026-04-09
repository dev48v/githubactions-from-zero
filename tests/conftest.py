"""
STEP 3: pytest fixtures — reusable test data and setup shared across all tests.

WHY conftest.py: pytest automatically discovers this file and makes its fixtures
     available to ALL test files in the same directory. Instead of repeating mock
     data in every test file, we define it once here.

WHY we mock instead of calling the real API:
     1. Tests must be DETERMINISTIC — the real API returns different articles every time
     2. Tests must be FAST — network calls add seconds per test
     3. Tests must work OFFLINE — CI runners may have restricted internet
     4. Tests must be FREE — the GNews API has a 100 requests/day rate limit;
        a CI pipeline running 50 times a day would burn through that instantly
"""
import os

import pytest

# WHY: Set environment variables BEFORE Django loads settings. When pytest
# imports our views/models, Django reads settings.py, which reads os.environ.
# These values must be set before that import chain starts.
os.environ.setdefault("SECRET_KEY", "test-secret-key-for-ci")
os.environ.setdefault("DEBUG", "True")
os.environ.setdefault("ALLOWED_HOSTS", "localhost,testserver")
os.environ.setdefault("GNEWS_API_KEY", "fake-key-for-testing")


@pytest.fixture
def mock_articles():
    """
    Fake article data matching the GNews API response shape.

    WHY: These dicts have the same structure as real GNews articles. Our views
    and templates expect specific keys (title, description, url, image, source).
    By using the same shape, our tests verify the REAL code path — not a
    simplified version of it.
    """
    return [
        {
            "title": "Python 4.0 Released with Major Performance Improvements",
            "description": "The Python team announces version 4.0 with 3x faster execution.",
            "content": "Full article content about Python 4.0 release...",
            "url": "https://example.com/python-4",
            "image": "https://example.com/python-4.jpg",
            "publishedAt": "2026-04-09T10:30:00Z",
            "source": {
                "name": "Tech News Daily",
                "url": "https://example.com",
            },
        },
        {
            "title": "GitHub Actions Reaches 100 Million Workflow Runs",
            "description": "GitHub celebrates a major milestone in CI/CD adoption.",
            "content": "Full article content about GitHub Actions milestone...",
            "url": "https://example.com/github-actions",
            "image": "https://example.com/github-actions.jpg",
            "publishedAt": "2026-04-08T14:00:00Z",
            "source": {
                "name": "DevOps Weekly",
                "url": "https://devopsweekly.com",
            },
        },
    ]
