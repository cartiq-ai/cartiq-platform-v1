# Roadmap

Priorities are ordered within each tier. See each package's roadmap for finer detail:
- [cartiq-api roadmap](../cartiq-api/docs/roadmap.md)
- [cartiq-crawler roadmap](../cartiq-crawler/docs/roadmap.md)
- [cartiq-ui roadmap](../cartiq-ui/docs/roadmap.md)

## Near-Term (Next 1–2 Months)

### cartiq-api
- [ ] **Migrate to Claude Agent SDK + Ollama Cloud** — Replace OpenAI/SearxNG/ULFOM with Claude Agent SDK (base_url=ollama.com/api), Ollama web_search/fetch MCP tools, skills-based agent architecture. Remove LLMProgram, workflows, 14 YAML files. (4 phases, ~3 weeks)
- [ ] Add structured test suite (pytest) for core services and API endpoints
- [ ] Add input validation on all v1 API endpoints
- [ ] Evaluate removing server-rendered Jinja2 pages in favor of Vue.js SPA only
- [ ] Add monitoring/metrics dashboard
- [ ] Implement TLS support for NNG communication
- [ ] Add dead letter queue for permanently failed tasks

### cartiq-crawler
- [ ] Fix hardcoded fastqueue path — make it a proper pip/Poetry dependency or use relative path
- [ ] Restore PostgreSQL/asyncpg support alongside SQLite
- [ ] Add authentication on API endpoints
- [ ] Add input validation on all endpoints
- [ ] Add dead letter queue for failed FastQueue tasks

### cartiq-ui
- [ ] Fill in empty component directories with base UI components (Button, Modal, Input, Card, Spinner, Toast)
- [ ] Create shared TypeScript types in `types/`
- [ ] Add keyboard shortcut for search (`Ctrl+K`)
- [ ] Add dark mode support
- [ ] Add loading/error/empty states to all views consistently

### Cross-Cutting
- [ ] Add basic monorepo tooling (root-level scripts for dev, test, lint across packages)
- [ ] Create a `.claude/` or root-level CLAUDE.md for the monorepo

## Medium-Term (3–6 Months)

### cartiq-api
- [ ] Multi-node NNG queue clustering for high availability
- [ ] Priority-based task queues
- [ ] Enhanced caching strategy (cache invalidation, TTL tuning)
- [ ] API rate limiting
- [ ] Comprehensive API documentation (OpenAPI annotations)

### cartiq-crawler
- [ ] Proxy support for crawling
- [ ] Robots.txt compliance improvements
- [ ] Enhanced LLM model management (model versioning, A/B testing)
- [ ] Structured data extraction for non-product page types
- [ ] Crawl scheduling improvements (time-of-day, priority)

### cartiq-ui
- [ ] PWA support (service worker, offline mode, push notifications)
- [ ] Accessibility audit and remediation (screen reader, keyboard nav, ARIA)
- [ ] End-to-end tests with Cypress or Playwright
- [ ] Component storybook or documentation
- [ ] Performance optimization (virtual scrolling, image lazy loading, code splitting)

### Cross-Cutting
- [ ] Unified CI/CD with proper test and lint stages
- [ ] Staging environment for pre-prod validation
- [ ] Database backup and restore procedures
- [ ] Automated code quality checks in CI

## Long-Term (6+ Months)

- [ ] Replace CapRover with Kubernetes-based deployment
- [ ] Multi-region deployment support
- [ ] Real-time analytics dashboard for crawl and search metrics
- [ ] Third-party e-commerce platform integrations (Shopify, WooCommerce)
- [ ] Admin panel for domain and crawl management
- [ ] Public API for partners
- [ ] Multi-tenant architecture

## Completed Milestones

- [x] Monorepo conversion (Dec 2025)
- [x] NNG queue migration from Redis/ARQ
- [x] NNG pub/sub migration from Redis with discovery protocol
- [x] FastQueue brokerless task queue implementation
- [x] LLM-based page classification with local GGUF models
- [x] JavaScript rendering with Playwright + smart detection
- [x] Vue.js 3 SPA with core search/auth/dashboard flows
- [x] Magic link authentication
- [x] SSE real-time search progress streaming
