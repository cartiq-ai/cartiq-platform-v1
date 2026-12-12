# CartIQ API Documentation

## Index

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | NNG queue/pubsub design, module map, data flow |
| [status.md](status.md) | Current implementation status per module |
| [roadmap.md](roadmap.md) | Planned work and priorities |
| [archive/](archive/) | Historical docs from NNG migration (completed work) |

## Package Overview

CartIQ API is the user-facing backend. It handles authentication, AI-powered search query processing, product recommendations, and real-time result streaming via SSE.

**Tech**: Python 3.11, FastAPI, NNG (queue + pub/sub), Redis (cache), SQLAlchemy (async), PostgreSQL + PgBouncer.

See [../README.md](../README.md) for quick start and API endpoint listing.
