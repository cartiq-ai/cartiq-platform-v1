# CartIQ API Roadmap

Priorities within each tier are ordered.

## Near-Term (Next 1–2 Months)

- [ ] **Migrate to Claude Agent SDK + Ollama Cloud** — Phase 1: Infrastructure (install SDK, Ollama MCP server). Phase 2: Shopping agent (skills/product-search, POST /agent/search, SSE streaming). Phase 3: Crawler config agent (skills/domain-analysis, POST /agent/crawler-config). Phase 4: Cutover (remove LLMProgram, workflows, 14 YAML files, openai dep).
- [ ] Add structured test suite (pytest) for core services and API endpoints
- [ ] Add input validation on all v1 API endpoints
- [ ] Evaluate removing server-rendered Jinja2 pages in favor of Vue.js SPA only
- [ ] Add monitoring/metrics dashboard
- [ ] Implement TLS support for NNG communication
- [ ] Add dead letter queue for permanently failed tasks
- [ ] Add API rate limiting on public endpoints

## Medium-Term (3–6 Months)

- [ ] Multi-node NNG queue clustering for high availability
- [ ] Priority-based task queues
- [ ] Enhanced caching strategy (cache invalidation, TTL tuning per response type)
- [ ] Comprehensive OpenAPI documentation annotations
- [ ] Structured logging with correlation IDs across services

## Long-Term (6+ Months)

- [ ] Multi-tenant architecture
- [ ] Public API for third-party partners
- [ ] Real-time analytics dashboard for search metrics
- [ ] A/B testing framework for LLM prompt variations
- [ ] Multi-region deployment for lower latency

## Completed

- [x] NNG task queue (migrated from Redis/ARQ)
- [x] NNG pub/sub with discovery protocol (migrated from Redis pub/sub)
- [x] Magic link authentication
- [x] AI search agent with multimodal support
- [x] Product recommendations engine
- [x] SSE real-time search progress streaming
- [x] JSONSchema validation for LLM tool outputs
- [x] Alembic database migrations
- [x] Sentry/GlitchTip error tracking
- [x] V1 REST API for Vue.js frontend
- [x] Anonymous user/session middleware
- [x] Category and partner management
- [x] SEO support (URL slugs, meta tags)
