# githubactions-from-zero

![CI](https://github.com/dev48v/githubactions-from-zero/actions/workflows/ci.yml/badge.svg)

**Day 11 of [TechFromZero](https://dev48v.infy.uk/techfromzero.php)** — a real CI/CD pipeline with GitHub Actions that auto-tests, auto-lints, and auto-deploys a Django JSON API. Not a toy example — a production-grade workflow built from scratch, one concept at a time.

## Architecture

```
Developer pushes code
        ↓
GitHub Actions Runner (ubuntu-latest)
  ├── Checkout → Setup Python → Cache pip deps
  ├── Lint (flake8) → catch style issues and bugs
  ├── Test (pytest) → run 17 tests across Python 3.10, 3.11, 3.12
  └── Deploy (curl → Render deploy hook) → main branch only
        ↓
Render rebuilds → Live at django-from-zero.onrender.com
```

## Quick Start

```bash
# Clone the repo
git clone https://github.com/dev48v/githubactions-from-zero.git
cd githubactions-from-zero

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env
# Edit .env and add your GNews API key (get one free at https://gnews.io)

# Run tests (no API key needed — tests use mocks)
pytest -v

# Run linter
flake8 news/ tests/ config/

# Start development server
python manage.py runserver
# Visit: http://localhost:8000/health/
```

## API Endpoints

| Method | URL | Returns | Purpose |
|--------|-----|---------|---------|
| GET | `/health/` | `{"status": "ok"}` | CI health check, load balancer check |
| GET | `/api/headlines/` | `{"articles": [...]}` | Top headlines from GNews |
| GET | `/api/headlines/?category=technology` | `{"articles": [...]}` | Headlines filtered by category |
| GET | `/api/search/?q=python` | `{"articles": [...], "query": "python"}` | Search articles |

## What You'll Learn

| Concept | Step | Why It Matters |
|---------|------|----------------|
| Workflow basics | Step 2 | Runners, checkout, setup — the foundation |
| Writing testable code | Step 3 | Mock external APIs, test edge cases |
| CI test automation | Step 4 | Run tests on every push, catch bugs early |
| Static analysis | Step 5 | Lint catches bugs tests miss |
| Matrix testing | Step 6 | Test across Python versions in parallel |
| Dependency caching | Step 7 | Cut install time from 30s to 5s |
| Branch protection | Step 8 | Block merges until CI passes |
| Continuous Deployment | Step 9 | Auto-deploy on push to main |
| Secrets management | Step 10 | Keep credentials out of code |

## Step-by-Step Guide

Each commit in this repo teaches one CI/CD concept. Read them in order:

### Step 1 — Project Scaffold
**Commit:** `feat: project scaffold — Django JSON API with news endpoints`

The Django app we'll automate. A JSON API with 3 endpoints (health, headlines, search) that calls the GNews API. No templates, no static files — pure JSON responses that are easy to test.

**Key files:** `news/views.py`, `news/news_client.py`, `config/settings.py`

### Step 2 — First Workflow
**Commit:** `feat: first workflow — checkout, setup Python, install deps`

Your first `.github/workflows/ci.yml`. Triggers on push to main. Four steps: checkout code, install Python, install pip packages, verify Django setup.

**Key file:** `.github/workflows/ci.yml`

### Step 3 — Test Suite
**Commit:** `feat: pytest test suite — unit tests for views and API client`

17 tests covering views and the API client. Uses `unittest.mock.patch` to mock the GNews API — no real HTTP calls, no API key needed, tests run offline.

**Key files:** `tests/test_views.py`, `tests/test_news_client.py`, `tests/conftest.py`

### Step 4 — CI Test Stage
**Commit:** `feat: test stage in CI — run pytest with coverage reporting`

Add `pytest --cov` to the workflow. Coverage reports show which lines are tested. If any test fails, the commit gets a red X.

### Step 5 — Linting
**Commit:** `feat: linting stage — catch code style issues with flake8`

Add flake8 to CI, running BEFORE tests (fail fast). Configuration in `setup.cfg` so developers and CI use the same rules.

**Key file:** `setup.cfg`

### Step 6 — Matrix Testing
**Commit:** `feat: matrix testing — test across Python 3.10, 3.11, 3.12`

`strategy.matrix` runs tests on 3 Python versions in parallel. `fail-fast: false` ensures all versions run to completion.

### Step 7 — Dependency Caching
**Commit:** `feat: dependency caching — speed up CI builds with pip cache`

`actions/cache@v4` stores pip downloads between runs. Cache key includes `requirements.txt` hash — changes invalidate the cache automatically.

### Step 8 — PR Checks
**Commit:** `feat: PR checks — run CI on pull requests for branch protection`

Add `pull_request` trigger. Combined with GitHub's branch protection rules, this blocks merging until CI passes.

### Step 9 — Deploy Workflow
**Commit:** `feat: deploy workflow — auto-deploy to Render on push to main`

A separate `deploy.yml` that triggers Render's deploy hook via `curl`. Only runs on main — never on feature branches.

**Key file:** `.github/workflows/deploy.yml`

### Step 10 — Secrets & Environments
**Commit:** `feat: secrets and environment config — secure your CI/CD pipeline`

GitHub Environments with protection rules. `${{ secrets.RENDER_DEPLOY_HOOK_URL }}` injects the deploy hook URL at runtime, masked in logs.

## Setting Up Secrets

To enable the deploy workflow, you need to configure one secret:

1. **Get the Render deploy hook URL:**
   - Go to your Render dashboard → select your service → Settings → Deploy Hook
   - Copy the URL (it looks like `https://api.render.com/deploy/srv-xxx?key=yyy`)

2. **Add it as a GitHub Secret:**
   - Go to your repo → Settings → Secrets and variables → Actions
   - Click "New repository secret"
   - Name: `RENDER_DEPLOY_HOOK_URL`
   - Value: paste the deploy hook URL

3. **(Optional) Set up GitHub Environment:**
   - Go to Settings → Environments → New environment → name it "production"
   - Add protection rules: Required reviewers, Deployment branches (main only)

## Project Structure

```
githubactions-from-zero/
├── .github/workflows/
│   ├── ci.yml              ← CI: lint + test on push/PR
│   └── deploy.yml          ← CD: deploy to Render on push to main
├── config/                 ← Django project configuration
├── news/                   ← News API app (views, client, URLs)
├── tests/                  ← pytest test suite (17 tests)
├── requirements.txt        ← All dependencies with WHY comments
├── setup.cfg               ← flake8 configuration
├── pytest.ini              ← pytest configuration
└── .env.example            ← Environment variable template
```

## Dependencies

| Package | Purpose |
|---------|---------|
| Django 5.1+ | Web framework — routing, views, middleware |
| requests | HTTP client for GNews API |
| python-dotenv | Load .env files for local development |
| gunicorn | Production WSGI server |
| pytest | Testing framework |
| pytest-django | Django integration for pytest |
| pytest-cov | Code coverage reporting |
| flake8 | Static analysis / linting |

## Series

This is **Day 11** of a 50-day series. A new technology every day, built from scratch.

See all days: [dev48v.infy.uk/techfromzero.php](https://dev48v.infy.uk/techfromzero.php)
