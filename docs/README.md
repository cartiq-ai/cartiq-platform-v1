# CartIQ Engineering Documentation

## Index

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | System-wide architecture and data flow |
| [status.md](status.md) | Current implementation status of each component |
| [roadmap.md](roadmap.md) | Planned work, priorities, and future direction |
| [development.md](development.md) | Local development setup and workflows |
| [deployment.md](deployment.md) | Deployment architecture and CI/CD |

## System Overview

CartIQ is an AI-powered e-commerce search and product discovery platform. It combines:

- **Web crawling** with local LLM-based classification to ingest product data from e-commerce domains
- **AI search** (LLM + NNG pub/sub) that streams results to the user in real time
- **Vue.js SPA** frontend with responsive design for mobile and desktop

## Package Map

```
cartiq/
  cartiq-api/       FastAPI backend — search, auth, user mgmt, recommendations
  cartiq-crawler/   FastAPI backend — web crawling, LLM parsing, sitemap discovery
  cartiq-ui/        Vue.js 3 SPA — search interface, dashboard, real-time SSE
```

Each package has its own tooling (Poetry for Python, npm for Vue) and can be developed independently.

## Package Documentation

Each package maintains detailed documentation in its own `docs/` directory:

| Package | Docs Index | Architecture | Status | Roadmap |
|---------|-----------|-------------|--------|---------|
| cartiq-api | [docs/](../cartiq-api/docs/README.md) | [architecture](../cartiq-api/docs/architecture.md) | [status](../cartiq-api/docs/status.md) | [roadmap](../cartiq-api/docs/roadmap.md) |
| cartiq-crawler | [docs/](../cartiq-crawler/docs/README.md) | [architecture](../cartiq-crawler/docs/architecture.md) | [status](../cartiq-crawler/docs/status.md) | [roadmap](../cartiq-crawler/docs/roadmap.md) |
| cartiq-ui | [docs/](../cartiq-ui/docs/README.md) | [architecture](../cartiq-ui/docs/architecture.md) | [status](../cartiq-ui/docs/status.md) | [roadmap](../cartiq-ui/docs/roadmap.md) |

The monorepo-level docs remain the authoritative high-level view. Package docs provide finer granularity for implementation work.
