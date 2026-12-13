# CartIQ platform v1 (archived)

> **This repository is archived and no longer maintained.** It is the first CartIQ platform: a
> Python crawler, search API, MCP server and Vue/Astro front ends over one Postgres database.
> It has been superseded by the hosted CartIQ market API. Its front end and agent live on in
> [`cartiq-ai/cartiq-ui`](https://github.com/cartiq-ai/cartiq-ui) and [`cartiq-ai/cartiq-skills`](https://github.com/cartiq-ai/cartiq-skills),
> and the crawler in [`cartiq-ai/cartiq-crawler`](https://github.com/cartiq-ai/cartiq-crawler).
> Published as a single snapshot for reference.


AI-powered e-commerce search and product discovery platform.

## What It Does

CartIQ crawls e-commerce websites, classifies content with local LLMs, extracts structured product data, and provides an intelligent search interface with real-time AI-powered results.

## Architecture

```
cartiq-crawler ──► PostgreSQL ◄── cartiq-api ──► cartiq-ui (Vue.js SPA)
  (web crawling)      (data)       (search API)      (user interface)
```

| Package | Stack | Purpose |
|---------|-------|---------|
| [cartiq-api](cartiq-api/) | Python 3.11, FastAPI, NNG, Redis | Search API, auth, recommendations, real-time SSE |
| [cartiq-crawler](cartiq-crawler/) | Python 3.12, FastAPI, FastQueue, Playwright, llama.cpp | Web crawling, LLM classification, product extraction |
| [cartiq-ui](cartiq-ui/) | Vue 3, TypeScript, TailwindCSS, Pinia | Search interface, dashboard, real-time task tracking |

## Documentation

**Monorepo-level** (high-level overview):
- [Architecture](docs/architecture.md) — system design and data flow
- [Status](docs/status.md) — current implementation status per component
- [Roadmap](docs/roadmap.md) — planned work and priorities
- [Development](docs/development.md) — local setup and workflows
- [Deployment](docs/deployment.md) — CI/CD and infrastructure

**Package-level** (detailed implementation docs):
- [cartiq-api docs](cartiq-api/docs/README.md)
- [cartiq-crawler docs](cartiq-crawler/docs/README.md)
- [cartiq-ui docs](cartiq-ui/docs/README.md)

## Quick Start

```bash
# API
cd cartiq-api && poetry install && poetry run uvicorn app.main:app --port 8000 --reload

# Crawler
cd cartiq-crawler && poetry install && poetry run uvicorn app.main:app --port 8001 --reload

# UI
cd cartiq-ui && npm install && npm run dev    # → localhost:3000
```

## Deployment

Push to `prod` or `dev` branch triggers CapRover deploy via GitHub Actions.
