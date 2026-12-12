# CartIQ Crawler Status

Last updated: 2026-05-25

## Complete

- FastAPI server with REST API and Jinja2 templates
- Sitemap discovery and URL extraction
- LLM-based page classification (product/category/homepage/blog/other) via local GGUF models
- LLM-based product data extraction (structured JSON output)
- JavaScript rendering with Playwright + smart SPA detection (confidence scoring, configurable threshold)
- Browser pool management (2–5 instances, health monitoring, context cleanup)
- FastQueue brokerless task distribution (NNG surveyor-respondent, immediate ACK)
- Redis rate limiting (leaky bucket per domain, atomic Lua scripts)
- Domain configuration via JSON fixtures in `fixtures/domains/`
- Crawl and parser log storage with compression (zlib)
- Health check, metrics, and status monitoring endpoints
- Alembic database migrations
- Docker Compose for local development (includes Redis)
- Dockerfile with multi-stage build, PM2, PgBouncer

## In Progress / Needs Work

### Critical

| Issue | Detail |
|-------|--------|
| Hardcoded dependency path | `fastqueue = { path = "../fastqueue" }` in pyproject.toml — breaks on other machines |
| No auth on API endpoints | All crawler API endpoints are unauthenticated |
| Missing input validation | Several endpoints lack proper request validation |
| No structured test suite | Only ad-hoc test scripts (`test_enhanced_fastqueue.py`, `test_reliability.py`) |
| SQLite-only in production | asyncpg dependency was removed due to compilation issues; PostgreSQL support not restored |

### Technical Debt

| Area | Detail |
|------|--------|
| Session management | Duplicated patterns across services; inconsistent async session handling |
| Error handling | Inconsistent patterns in worker functions; missing custom exception types |
| Dead letter queue | No handling for permanently failed tasks |
| Proxy support | No proxy support for crawling |
| Code formatting | No black/isort configuration |
| CI/CD | Relies on monorepo-level deploy; no test/lint stages |

### Module-by-Module Status

| Module | Status | Notes |
|--------|--------|-------|
| `app/main.py` | Complete | Startup/shutdown lifecycle with FastQueue init |
| `app/database.py` | Complete | Async SQLAlchemy with connection pooling |
| `app/scheduler.py` | Complete | URL scanning scheduler |
| `routers/base.py` | Complete | Template rendering |
| `routers/domain.py` | Needs auth + validation | Domain CRUD |
| `routers/urls.py` | Needs auth + validation | URL listing |
| `routers/jobs.py` | Needs auth + validation | Job queue monitoring |
| `routers/logs.py` | Needs auth + validation | Crawl/parser log retrieval |
| `routers/monitoring.py` | Complete | Health, metrics, status endpoints |
| `routers/fastqueue_jobs.py` | Needs auth + validation | FastQueue job management |
| `models/base.py` | Complete | Base model with timestamps |
| `models/crawl.py` | Complete | Domain, URL, CrawlLog, ParserLog, DomainSettings |
| `services/sitemap_crawl.py` | Complete | Sitemap parsing and URL extraction |
| `services/javascript_renderer.py` | Complete | SPA detection + Playwright rendering |
| `services/browser_pool.py` | Complete | Connection pooling with cleanup |
| `services/llm_parse.py` | Complete | GGUF model inference (classify + extract) |
| `services/page_analysis.py` | Complete | HTML analysis pipeline |
| `services/rate_limiter.py` | Complete | Redis leaky bucket per domain |
| `services/enhanced_fastqueue_service.py` | Complete | Brokerless queue with immediate ACK |
| `worker/` | Complete | Worker functions with FastQueue integration |
