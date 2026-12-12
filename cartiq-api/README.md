# CartIQ API

AI-powered e-commerce search and product discovery backend.

## Key Features

- **AI Search**: LLM-powered conversational product search with real-time streaming (SSE)
- **Magic Link Authentication**: Passwordless email-based login
- **Product Recommendations**: AI-driven product suggestions
- **Multimodal Search**: Text and image search support
- **Real-Time Updates**: NNG pub/sub with SSE for live search progress
- **Anonymous Sessions**: User tracking without requiring login

## Tech Stack

Python 3.11, FastAPI, SQLAlchemy (async), NNG (queue + pub/sub), Redis (caching), Jinja2, PostgreSQL + PgBouncer.

## Quick Start

```bash
cd cartiq-api
poetry install
# Configure environment variables (DATABASE_URL, REDIS_HOST, NNG_*, OPENAI_API_KEY, etc.)

# Run API server
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run NNG worker
poetry run python app/worker_runner.py

# Run database migrations
poetry run alembic upgrade head
```

## API Endpoints

| Router | Prefix | Purpose |
|--------|--------|---------|
| `auth` | `/auth` | Magic link login, session management |
| `search` | `/search` | AI search with SSE streaming |
| `task` | `/task` | Task status and progress |
| `recommendations` | `/recommendations` | Product recommendations |
| `user` | `/user` | User profile and preferences |
| `seo` | `/seo` | SEO-friendly URL slugs |
| `config` | `/config` | Client configuration |
| `v1` | `/v1` | REST API for Vue.js frontend (auth, search, products, users) |

## Documentation

- [Architecture](docs/architecture.md) — NNG queue/pubsub design, module map
- [Status](docs/status.md) — current implementation status per module
- [Roadmap](docs/roadmap.md) — planned work and priorities
