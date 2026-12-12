# CartIQ Architecture

## High-Level Data Flow

```
                    ┌──────────────┐
  E-commerce Sites  │  cartiq-     │  structured product data
  ─────────────────►│  crawler     ├───────────────────┐
  (sitemaps, HTML)  └──────────────┘                   │
                                                       ▼
                                              ┌─────────────────┐
                    ┌──────────────┐          │   PostgreSQL     │
  User Queries      │  cartiq-api  │◄────────►│   (shared DB)   │
  ─────────────────►│  (FastAPI)   │          └─────────────────┘
                    └──────┬───────┘
                           │ SSE (NNG pub/sub)
                           ▼
                    ┌──────────────┐
                    │  cartiq-ui   │
                    │  (Vue.js 3)  │
                    └──────────────┘
```

## Component Details

### cartiq-api — Search & Recommendations Engine

> For detailed module map and NNG topology, see [cartiq-api/docs/architecture.md](../cartiq-api/docs/architecture.md).

**Role**: The user-facing backend. Handles authentication, search query processing, product recommendations, and real-time result streaming.

**Tech**: Python 3.11, FastAPI, SQLAlchemy (async), NNG (queue + pub/sub), Redis (cache), Jinja2 (server-rendered fallback pages).

**Key Modules**:

| Module | Purpose |
|--------|---------|
| `routers/v1/` | REST API consumed by the Vue.js frontend |
| `services/agent.py` | AI agent that processes search queries via LLM |
| `services/nng_pubsub_compatibility.py` | NNG pub/sub layer (drop-in Redis replacement) |
| `services/nng_queue_service.py` | Task queue via NNG push/pull |
| `services/redis_service.py` | Redis caching for LLM responses and magic links |
| `services/task_manager.py` | Compatibility wrapper over NNG queue |
| `services/workflows/` | Multi-step agent workflows |
| `middlewares/user_session.py` | Anonymous user/session tracking |
| `models/` | SQLAlchemy models (user, product, search, recommendation, category, partner, SEO) |
| `worker/` | NNG-based worker processes |

**Queue Architecture** (migrated from Redis/ARQ to NNG):

```
FastAPI ──Push──► NNG Queue Service ──Pull──► Worker(s)
                    │
                    └──Rep──► Control/status queries
```

**Pub/Sub Architecture** (migrated from Redis to NNG with discovery):

```
Agent (publisher) ──Pub──► NNG Pub Socket ──►
                                              ├──► SSE endpoint (subscriber)
Discovery Bus ──► Service registry            ├──► Task progress subscriber
  (tcp://:5560)                               └──► Other subscribers
```

### cartiq-crawler — Web Crawling & Data Extraction

> For detailed module map and FastQueue design, see [cartiq-crawler/docs/architecture.md](../cartiq-crawler/docs/architecture.md).

**Role**: Discovers, crawls, classifies, and extracts structured data from e-commerce websites.

**Tech**: Python 3.12, FastAPI, SQLAlchemy (async), FastQueue (custom brokerless queue), Playwright, llama-cpp-python, Redis (rate limiting).

**Data Pipeline**:

```
Domain Config ──► Sitemap Discovery ──► URL Queue ──► FastQueue Worker
                                                           │
                                              ┌────────────┘
                                              ▼
                                   aiohttp fetch (static)
                                   Playwright fetch (JS-heavy)
                                              │
                                              ▼
                                   LLM Classification
                                   (product/category/blog/other)
                                              │
                                              ▼
                                   Product Parser (LLM extraction)
                                              │
                                              ▼
                                   Database (crawl_logs, parser_logs)
```

**Key Modules**:

| Module | Purpose |
|--------|---------|
| `services/sitemap_crawl.py` | Sitemap.xml discovery and URL extraction |
| `services/javascript_renderer.py` | Playwright-based rendering for SPAs with smart detection |
| `services/browser_pool.py` | Browser instance pool (2–5 instances) |
| `services/llm_parse.py` | Local GGUF model inference (classification + extraction) |
| `services/page_analysis.py` | HTML analysis pipeline |
| `services/rate_limiter.py` | Redis-based leaky bucket per domain |
| `enhanced_fastqueue_service.py` | Brokerless task queue with immediate ACK pattern |
| `models/` | Domain, URL, CrawlLog, ParserLog |

**FastQueue Design**:
- Surveyor-respondent pattern via NNG
- Immediate ACK to prevent message drops
- Worker receives task → queues internally → sends ACK → executes in background

### cartiq-ui — Vue.js Frontend

> For detailed component tree and store interfaces, see [cartiq-ui/docs/architecture.md](../cartiq-ui/docs/architecture.md).

**Role**: Single-page application providing search interface, user dashboard, and real-time task tracking.

**Tech**: Vue 3, TypeScript, Vite, Pinia, Vue Router, TailwindCSS, Headless UI, Axios.

**Routes**:

| Route | Auth | Purpose |
|-------|------|---------|
| `/` | Public | Landing page with hero search |
| `/login` | Guest | Magic link login |
| `/verify` | Public | Magic link verification |
| `/dashboard` | Auth | User stats, recent searches |
| `/search` | Auth | AI search interface |
| `/tasks` | Auth | Real-time task progress |
| `/profile` | Auth | User profile settings |

**State Management**:
- `authStore` — session token, user state, login/logout
- `realtimeStore` — SSE connection, task progress messages
- `notificationsStore` — toast notifications

**Real-Time**: SSE via EventSource connected to `/v1/search/{id}/stream`, backed by NNG pub/sub on the server.

## Shared Infrastructure

**Database**: PostgreSQL with PgBouncer connection pooling. Both API and crawler connect to their own logical databases (or schemas) but share the same PG instance in deployment.

**Redis**: Used for:
- API: LLM response caching, magic link tokens
- Crawler: Rate limiting (leaky bucket per domain)

**NNG**: Used for:
- API: Task queue (push/pull) + pub/sub (with discovery bus)
- Crawler: FastQueue surveyor-respondent protocol

**Deployment**: CapRover via GitHub Actions. Push to `prod` or `dev` branch triggers tarball deploy. Each package has its own `captain-definition` and `Dockerfile`.
