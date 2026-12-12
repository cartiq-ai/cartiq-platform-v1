# CartIQ API Architecture

## High-Level Data Flow

```
User/Browser ──► FastAPI ──► NNG Queue (Push) ──► Worker (Pull)
                    │                                    │
                    │ LLM Calls                          │ Task execution
                    ▼                                    ▼
              OpenAI API                           SQLite (task metadata)
                    │
                    │ NNG Pub
                    ▼
              NNG Pub/Sub ──► SSE ──► Vue.js Frontend
              (task progress streaming)
```

## NNG Queue Architecture

Migrated from Redis/ARQ. Uses NNG Push/Pull for task distribution with a control channel for status queries.

```
FastAPI (lifespan startup)
  └── NNG Queue Service (Push socket: tcp://:5555)
        │
        ├── Push ──► Worker 1 (Pull socket)
        ├── Push ──► Worker N (Pull socket)
        │
        └── Rep socket (tcp://:5556) — control/status queries
              ├── Task status
              ├── Task abortion
              └── Retry mechanism
```

**Task Lifecycle:**
1. API enqueues task via `TaskManager` (compatibility wrapper)
2. NNG queue service pushes task with metadata to workers
3. Worker pulls task, updates SQLite status, executes asynchronously
4. Status queryable via control socket

**Task persistence**: SQLite database (task metadata only, not payloads).

## NNG Pub/Sub with Discovery

Migrated from Redis pub/sub. Uses NNG Pub/Sub0 with a Bus-based discovery protocol for service announcement and auto-reconnection.

```
Discovery Bus (tcp://:5560)
  ├── Publisher announcements (service type, address, heartbeat)
  ├── Subscriber lookups
  └── TTL-based cleanup (stale services removed)

Publisher (e.g., Agent service)
  └── Pub socket (tcp://:5557) ──► topics: task:{task_id}

Subscribers (e.g., SSE endpoints)
  └── Sub0 sockets ──► subscribe to task:{task_id}
```

**Discovery Protocol:**
- Publishers announce on the discovery bus with service type + address
- Heartbeat messages maintain liveness
- Subscribers query the bus to find publishers
- Auto-reconnection with exponential backoff on failure

## Module Map

### Routers

| Router | File | Purpose |
|--------|------|---------|
| Auth | `routers/auth.py` | Magic link login, token verification, session management |
| Search | `routers/search.py` | AI search initiation, SSE streaming, search history |
| Task | `routers/task.py` | Task status queries, progress streaming |
| Recommendations | `routers/recommendations.py` | Product recommendations engine |
| User | `routers/user.py` | Profile, preferences, saved items |
| SEO | `routers/seo.py` | URL slugs, meta tags |
| Config | `routers/config.py` | Client configuration |
| V1 Auth | `routers/v1/auth.py` | REST API auth endpoints |
| V1 Search | `routers/v1/search.py` | REST API search endpoints |
| V1 Products | `routers/v1/products.py` | REST API product endpoints |
| V1 Users | `routers/v1/users.py` | REST API user endpoints |

### Services

| Service | File | Purpose |
|---------|------|---------|
| Agent | `services/agent.py` | LLM-powered search agent |
| NNG Queue | `services/nng_queue_service.py` | Task queue (Push/Pull + Rep control) |
| NNG PubSub Compat | `services/nng_pubsub_compatibility.py` | Drop-in Redis pub/sub replacement |
| NNG Discovery | `services/nng_discovery.py` | Service discovery bus |
| NNG Reconnection | `services/nng_reconnection.py` | Auto-reconnect with backoff |
| Redis | `services/redis_service.py` | Cache (LLM responses, magic links) |
| Task Manager | `services/task_manager.py` | Compatibility wrapper over NNG queue |
| Queue Initializer | `services/queue_initializer.py` | FastAPI lifespan handler |
| Email | `services/email_service.py` | SMTP email sending (magic links) |
| Workflows | `services/workflows/` | Multi-step agent workflows |

### Models

| Model | File | Purpose |
|-------|------|---------|
| User | `models/user.py` | User accounts, anonymous sessions |
| Product | `models/product.py` | Product data |
| Search | `models/search.py` | Search sessions and history |
| Recommendation | `models/recommendation.py` | Recommendation data |
| Category | `models/category.py` | Product categories |
| Partner | `models/partner.py` | Partner integrations |
| SEO | `models/seo.py` | SEO metadata |
| Base | `models/base.py` | Shared base model |

## Middleware

- **UserMiddleware** (`middlewares/user_session.py`) — tracks anonymous users via session cookies, creates persistent sessions on auth

## Worker

- **NNG Worker** (`worker/nng_worker.py`) — Pull socket, concurrent task execution, graceful shutdown, automatic status updates
- **Worker Runner** (`worker_runner.py`) — Process entry point

## Redis Usage (cache only)

Redis is preserved only for:
- LLM response caching
- Magic link token storage

Queue and pub/sub are fully migrated to NNG.
