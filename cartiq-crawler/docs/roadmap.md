# CartIQ Crawler Roadmap

Priorities within each tier are ordered.

## Near-Term (Next 1–2 Months)

- [ ] Fix hardcoded fastqueue dependency path in pyproject.toml
- [ ] Restore PostgreSQL/asyncpg support alongside SQLite
- [ ] Add input validation on all API endpoints
- [ ] Add authentication/authorization on API endpoints
- [ ] Implement dead letter queue for permanently failed FastQueue tasks
- [ ] Add structured test suite (pytest) for core services and API endpoints
- [ ] Standardize session management across services
- [ ] Add database indexes for frequently queried fields (url_hash, domain_id, last_crawl_at)
- [ ] Add code formatting config (black, isort)

## Medium-Term (3–6 Months)

- [ ] Proxy support for crawling
- [ ] Enhanced robots.txt compliance
- [ ] LLM model management (model versioning, A/B testing of classification accuracy)
- [ ] Structured data extraction for non-product page types (category pages, blogs)
- [ ] Crawl scheduling improvements (time-of-day awareness, priority queues)
- [ ] Connection pooling optimization for database
- [ ] Metrics collection for crawl performance monitoring

## Long-Term (6+ Months)

- [ ] Repository pattern refactoring (separate business logic from data access)
- [ ] Multi-node FastQueue clustering for high availability
- [ ] Admin dashboard for crawl management and monitoring
- [ ] Support for additional content types (JSON-LD, microdata)
- [ ] Multi-tenant domain configuration

## Completed

- [x] FastAPI server with REST API
- [x] Sitemap discovery and URL extraction
- [x] LLM-based page classification (local GGUF models)
- [x] LLM-based product data extraction
- [x] JavaScript rendering with Playwright + smart SPA detection
- [x] Browser pool management
- [x] FastQueue brokerless task queue (immediate ACK pattern)
- [x] Redis rate limiting (leaky bucket per domain)
- [x] Domain configuration via JSON fixtures
- [x] Health check and metrics endpoints
- [x] Alembic database migrations
- [x] Docker Compose for local development
- [x] Input validation and monitoring improvements
- [x] Rate limiter eval() fix (replaced with safe JSON parsing)
- [x] Dockerfile typo fix (COPT → COPY)
- [x] Undefined variable fixes in page_analysis.py
- [x] Async/sync query consistency fixes across routers
