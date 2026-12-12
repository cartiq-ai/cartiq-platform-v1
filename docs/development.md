# Development Guide

## Prerequisites

- Python 3.11+ (API) / 3.12+ (Crawler)
- Poetry (Python package manager)
- Node.js 18+ and npm
- Redis server (for caching and rate limiting)
- PostgreSQL (production) or SQLite (dev fallback)

## Quick Start

### 1. cartiq-api

```bash
cd cartiq-api
poetry install
cp .env.example .env  # if available; otherwise configure from pyproject.toml
# Edit .env with your DATABASE_URL, REDIS_HOST, etc.

# Run API server
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run NNG worker
poetry run python app/worker_runner.py

# Run migrations
poetry run alembic upgrade head
```

### 2. cartiq-crawler

```bash
cd cartiq-crawler
poetry install
poetry run python -m playwright install chromium
cp .env.example .env

# Option A: Docker Compose (includes Redis)
docker-compose up --build

# Option B: Manual
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8001 --reload
cd app && poetry run python fastqueue_worker.py
```

Note: The `fastqueue` dependency is a local path (`../fastqueue`). You'll need to clone and install it separately, or update the path in `pyproject.toml`.

### 3. cartiq-ui

```bash
cd cartiq-ui
npm install
npm run dev          # Starts on port 3000, proxies /v1 to localhost:8000
```

## Environment Variables

### API (cartiq-api)

| Variable | Purpose | Default |
|----------|---------|---------|
| `DATABASE_URL` | PostgreSQL connection string | — |
| `REDIS_HOST` | Redis host | localhost |
| `REDIS_PORT` | Redis port | 6379 |
| `NNG_PUSH_ADDRESS` | NNG task queue push address | tcp://127.0.0.1:5555 |
| `NNG_CONTROL_ADDRESS` | NNG queue control address | tcp://127.0.0.1:5556 |
| `NNG_PUB_ADDRESS` | NNG pub/sub address | tcp://127.0.0.1:5557 |
| `NNG_DISCOVERY_ADDRESS` | NNG discovery bus | tcp://127.0.0.1:5560 |
| `OPENAI_API_KEY` | LLM API key | — |
| `GLITCHTIP_DSN` | Sentry/GlitchTip DSN | — |
| `SMTP_*` | Email sending config | — |

### Crawler (cartiq-crawler)

| Variable | Purpose | Default |
|----------|---------|---------|
| `DATABASE_URL` | Database connection | sqlite+aiosqlite:///./crawl_data.db |
| `REDIS_HOST` | Redis host | localhost |
| `REDIS_PORT` | Redis port | 6379 |
| `FASTQUEUE_DISCOVERY_ADDRESS` | FastQueue worker discovery | — |
| `LLM_MODEL_PATH` | Path to GGUF model file | — |
| `ENABLE_JAVASCRIPT_RENDERING` | Enable Playwright | false |
| `WORKER_MAX_QUEUE_SIZE` | FastQueue max queue | 100 |
| `WORKER_MAX_CONCURRENT` | FastQueue concurrency | 4 |

## Database Migrations

Both Python packages use Alembic:

```bash
# In cartiq-api or cartiq-crawler:
poetry run alembic upgrade head          # Apply all migrations
poetry run alembic revision --autogenerate -m "description"  # Create new migration
```

## Project Conventions

### Python
- Package management: Poetry
- Code formatting: black (configured in API; add to crawler)
- Linting: flake8 (configured in API)
- Migrations: Alembic

### Vue.js
- Package management: npm
- Code formatting: Prettier
- Linting: ESLint + vue-tsc
- CSS: TailwindCSS

## Running Tests

There are no structured test suites yet. Current validation options:

```bash
# API: Syntax check
cd cartiq-api && python -m py_compile app/main.py

# Crawler: FastQueue reliability tests
cd cartiq-crawler/app && poetry run python test_enhanced_fastqueue.py

# Crawler: Browser pool tests
cd cartiq-crawler/app && poetry run python test_reliability.py

# UI: Type check
cd cartiq-ui && npm run type-check
```
