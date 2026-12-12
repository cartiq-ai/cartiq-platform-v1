# Implementation Status

Last updated: 2026-05-25

## cartiq-api

> For detailed per-module status, see [cartiq-api/docs/status.md](../cartiq-api/docs/status.md).

### Complete
- FastAPI server with Jinja2 templates and REST API (v1)
- Magic link authentication (email-based passwordless login)
- Anonymous user/session middleware
- AI search agent with LLM-powered query processing
- Multimodal search support (text + image)
- NNG task queue (migrated from Redis/ARQ)
- NNG pub/sub with discovery protocol (migrated from Redis pub/sub)
- Redis caching layer (LLM responses, magic links)
- Product recommendations engine
- SEO support (URL slugs, meta tags)
- Category and partner management
- Email service (aiosmtplib)
- Sentry/GlitchTip error tracking
- Alembic database migrations
- JSONSchema validation for LLM tool outputs
- Worker processes with NNG pull sockets

### In Progress / Needs Work
- Test coverage is minimal (no structured test suite)
- API input validation is inconsistent across routers
- No dedicated monitoring/metrics dashboard
- Server-rendered Jinja2 pages exist alongside Vue.js SPA — duplication to resolve

## cartiq-crawler

> For detailed per-module status, see [cartiq-crawler/docs/status.md](../cartiq-crawler/docs/status.md).

### Complete
- FastAPI server with REST API
- Sitemap discovery and URL extraction
- LLM-based page classification (product/category/homepage/blog/other)
- LLM-based product data extraction (local GGUF models via llama-cpp-python)
- JavaScript rendering with Playwright + smart SPA detection
- Browser pool management (connection reuse, health monitoring)
- FastQueue brokerless task distribution (immediate ACK pattern)
- Redis rate limiting (leaky bucket per domain)
- Domain configuration via JSON fixtures
- Crawl and parser log storage with monitoring endpoints
- Health check and metrics endpoints
- Alembic database migrations
- Docker Compose for local development

### In Progress / Needs Work
- Hardcoded absolute path dependency: `fastqueue = { path = "../fastqueue" }`
- No authentication/authorization on API endpoints
- Missing input validation on several endpoints
- No structured test suite
- No dead letter queue for failed tasks
- No proxy support for crawling
- TODO.md has accumulated stale/duplicate entries
- SQLite used for development; PostgreSQL asyncpg dependency was removed due to compilation issues

- TODO.md cleaned up and replaced with docs/roadmap.md

## cartiq-ui

> For detailed component inventory, see [cartiq-ui/docs/status.md](../cartiq-ui/docs/status.md).

### Complete
- Vue 3 + TypeScript + Vite project setup
- TailwindCSS + Headless UI component styling
- Pinia stores: auth, realtime, notifications
- Vue Router with auth guards
- Axios API client with base URL configuration
- Landing page (Home.vue)
- Login and magic link verification flow
- Dashboard view
- Search view with real-time SSE
- Tasks view with progress tracking
- Profile view
- Mobile-responsive components (MobileSearchSheet, MobileTaskCard)
- Real-time status indicator component
- NavBar with responsive layout
- Production build configured (`dist/` committed)

### In Progress / Needs Work
- Many component directories are empty (`common/`, `search/`, `ui/`, `user/`)
- `types/` and `utils/` directories are empty — no shared TypeScript types
- No keyboard shortcuts or accessibility features
- No dark mode
- No PWA/offline support
- No end-to-end tests
- UI component library is ad-hoc (no consistent base components like Button, Modal, Input)

## Cross-Cutting Concerns

| Concern | Status |
|---------|--------|
| Monorepo tooling | None — packages are independently managed |
| CI/CD | Basic — tarball deploy to CapRover on push to prod/dev |
| Testing | Minimal across all packages |
| Code formatting | black configured in API; none in crawler; ESLint+Prettier in UI |
| Documentation | Previously scattered across packages; now consolidated in docs/ |
| Monitoring | Sentry/GlitchTip in API only; basic health endpoints in crawler |
| Security | Magic link auth in API; no auth on crawler endpoints; no CSRF protection noted |
