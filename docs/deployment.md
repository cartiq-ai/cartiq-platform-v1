# Deployment

## Overview

CartIQ is deployed via **CapRover** (PaaS built on Docker). Each package has its own `Dockerfile` and `captain-definition` file, allowing independent deployment to separate CapRover apps.

```
GitHub (prod/dev branch)
  └── GitHub Actions (.github/workflows/deploy.yml)
        └── tarball of entire repo
              └── CapRover deploy
                    ├── cartiq-api (caprover app)
                    ├── cartiq-crawler (caprover app)
                    └── cartiq-ui (caprover app)
```

## CI/CD Pipeline

Triggered by push to `prod` or `dev` branch.

```yaml
# .github/workflows/deploy.yml
on:
  push:
    branches: ["prod", "dev"]
```

Steps:
1. Checkout repository (with submodules, full history)
2. Create tarball of entire codebase
3. Deploy to CapRover using `caprover/deploy-from-github@v1.0.1`
   - `prod` branch → production CapRover app
   - `dev` branch → development CapRover app

## Docker Architecture

### Pattern (shared by API and Crawler)

```
Multi-stage Docker build:
  1. Base: python:3.11/3.12-slim
  2. Install: system deps + Poetry + Python packages
  3. Runtime: PM2 + PgBouncer + app
```

### PM2 Process Management

Each Docker container runs multiple processes via PM2:
- FastAPI server (uvicorn)
- Worker process(es) (NNG or FastQueue)
- PgBouncer (PostgreSQL connection pooling)

Configuration: `scripts/ecosystem.config.json`

### PgBouncer

Connection pooling for PostgreSQL. Configured per-package via:
- `scripts/pgbouncer.ini`
- `scripts/generate_userlist.sh`
- `scripts/update_database_url.py`

### Captain Definition

Each package has a `captain-definition` file at its root that tells CapRover:
- Relative path within the tarball (e.g., `./cartiq-api`)
- Dockerfile location

## Environment Variables (Production)

All configuration is via environment variables set in CapRover's app configuration:

### cartiq-api
```
DATABASE_URL, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD,
NNG_PUSH_ADDRESS, NNG_CONTROL_ADDRESS,
NNG_PUB_ADDRESS, NNG_DISCOVERY_ADDRESS,
OPENAI_API_KEY, GLITCHTIP_DSN, DEPLOYMENT_ENV,
SMTP_HOST, SMTP_PORT, SMTP_USERNAME, SMTP_PASSWORD,
SECRET_KEY, JWT_ALGORITHM
```

### cartiq-crawler
```
DATABASE_URL, REDIS_HOST, REDIS_PORT, REDIS_PASSWORD,
FASTQUEUE_DISCOVERY_ADDRESS, LLM_MODEL_PATH,
ENABLE_JAVASCRIPT_RENDERING,
WORKER_MAX_QUEUE_SIZE, WORKER_MAX_CONCURRENT
```

### cartiq-ui
The Vue.js app is built at deploy time and served as static files, or served by a lightweight web server. Configure the API base URL for production.

## Secrets

Secrets are stored in GitHub and passed to CapRover:
- `CAPROVER_SERVER_PROD` / `CAPROVER_SERVER_DEV` — CapRover server URL
- `APP_NAME_PROD` / `APP_NAME_DEV` — CapRover app name
- `APP_TOKEN_PROD` / `APP_TOKEN_DEV` — CapRover app deploy token

## Branch Strategy

| Branch | Environment | CapRover App |
|--------|-------------|--------------|
| `main` | Local development | — |
| `dev` | Development/staging | Dev app |
| `prod` | Production | Prod app |

Workflow: `main` → PR to `dev` → test → PR to `prod` → deploy

## Health Checks

### API
- `GET /monitoring/health` (if available)
- NNG queue service status via control socket

### Crawler
- `GET /monitoring/health` — database connectivity
- `GET /monitoring/metrics` — URL/crawl/parse stats
- `GET /monitoring/status` — system resources (CPU, memory, disk)

## Rollback

CapRover maintains deploy history. Rollback via CapRover UI or CLI:

```bash
caprover deploy rollback --appName <app-name>
```
