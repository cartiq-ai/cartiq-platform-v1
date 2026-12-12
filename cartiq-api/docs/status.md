# CartIQ API Status

Last updated: 2026-05-25

## Complete

- FastAPI server with Jinja2 templates and REST API (v1)
- Magic link authentication (email-based passwordless login via aiosmtplib)
- Anonymous user/session middleware
- AI search agent with LLM-powered query processing
- Multimodal search (text + image)
- NNG task queue — migrated from Redis/ARQ (Push/Pull + Rep control)
- NNG pub/sub with discovery protocol — migrated from Redis pub/sub
- Redis caching layer (LLM responses, magic links)
- Product recommendations engine
- Category and partner management
- SEO support (URL slugs, meta tags)
- Email service (aiosmtplib)
- Sentry/GlitchTip error tracking
- Alembic database migrations
- JSONSchema validation for LLM tool outputs
- Worker processes with NNG pull sockets
- Lifespan-based service initialization (queue + pub/sub)
- Auto-reconnection with exponential backoff for NNG

## Planned Migration

The current OpenAI + LLMProgram + SearxNG + ULFOM agent stack is being replaced with Claude Agent SDK + Ollama Cloud. See [roadmap](roadmap.md) for the 4-phase migration plan.

## In Progress / Needs Work

### Critical

| Issue | Detail |
|-------|--------|
| No structured test suite | Only ad-hoc test scripts (`test_nng_queue.py`, `test_nng_discovery_pubsub.py`) |
| Inconsistent input validation | Not all v1 API endpoints have proper request validation |
| Duplicate frontend | Jinja2 server-rendered pages exist alongside Vue.js SPA — duplication to resolve |
| No API rate limiting | No throttling on public endpoints |

### Module-by-Module Status

| Module | Status | Notes |
|--------|--------|-------|
| `routers/auth.py` | Complete | Magic link flow |
| `routers/search.py` | Complete | SSE streaming search |
| `routers/task.py` | Complete | Task status via SSE |
| `routers/recommendations.py` | Complete | AI recommendations |
| `routers/user.py` | Complete | Profile management |
| `routers/seo.py` | Complete | URL slugs |
| `routers/config.py` | Complete | Client config |
| `routers/v1/auth.py` | Needs validation | REST auth endpoints |
| `routers/v1/search.py` | Needs validation | REST search |
| `routers/v1/products.py` | Needs validation | REST products |
| `routers/v1/users.py` | Needs validation | REST users |
| `services/agent.py` | **Deprecated** — migrating to Claude Agent SDK | LLM search agent |
| `services/workflows/` | **Deprecated** — migrating to skills | Agent workflows |
| `services/nng_queue_service.py` | Complete | Push/Pull + Rep control |
| `services/nng_pubsub_compatibility.py` | Complete | Drop-in Redis replacement |
| `services/nng_discovery.py` | Complete | Bus-based discovery |
| `services/nng_reconnection.py` | Complete | Exponential backoff |
| `services/redis_service.py` | Complete | Cache layer |
| `services/task_manager.py` | Complete | Queue wrapper |
| `services/queue_initializer.py` | Complete | Lifespan handler |
| `services/email_service.py` | Complete | SMTP email |
| `middlewares/user_session.py` | Complete | Anonymous sessions |
| `models/` | Complete | All 9 models |
| `worker/nng_worker.py` | Complete | NNG pull worker |
| `worker_runner.py` | Complete | Worker entry point |

## Cross-Cutting

| Concern | Status |
|---------|--------|
| Code formatting | black + flake8 configured |
| Error tracking | Sentry/GlitchTip active |
| Migrations | Alembic configured |
| Monitoring dashboard | Not implemented |
| TLS for NNG | Not implemented |
