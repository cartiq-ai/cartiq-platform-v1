# CartIQ Implementation Plan

> **Goal:** Extract core logic into a shared library, expose it as an MCP server for external AI agents, extract the Claude agent orchestration into its own package, overhaul the frontend to Astro + Vue islands with hyper-optimized SEO and agent e-commerce UX, and provide clear MCP setup instructions to users.

---

## Target Architecture

```
                    External Agents (MCP clients)
                              │
                    HTTP/SSE (token-auth)
                              │
┌─────────────────┐    ┌─────────────┐    ┌──────────────────┐
│    cartiq-mcp    │    │ cartiq-agent│    │   cartiq-api     │
│  (MCP server)    │◄───│ (Claude SDK)│◄───│  (FastAPI REST)  │
│  tools over DB   │    │ + Skills    │    │  + fastworker    │
└────────┬─────────┘    └─────────────┘    └────────┬─────────┘
         │                                           │
         ▼                                           ▼ HTTP REST + SSE
┌─────────────────┐                    ┌──────────────────────────┐
│   cartiq-core   │                    │   cartiq-astro           │
│  (shared lib)   │                    │  Astro 5 + Vue islands   │
│  DB + models +  │                    │  SSR + SSG + SEO         │
│    schemas      │                    │  + agent streaming UX    │
└────────┬─────────┘                    └──────────────────────────┘
         │                                    (cartiq-ui deprecated)
         │
     PostgreSQL  ◄───── cartiq-crawler ──────┘
                    (unchanged, accessed
                     via REST by MCP admin tools)
```

### Deprecations

| Component | Fate |
|-----------|------|
| `cartiq-ui/` (Vue 3 SPA) | **Deprecated.** All features ported to `cartiq-astro`. |
| Jinja2 templates in cartiq-api | **Deprecated.** All legacy routes removed. |
| Duplicated database.py / base.py | **Unified** in `cartiq-core`. |

---

## Phase 1: Extract `cartiq-core` Shared Library

> **Goal:** Eliminate duplication, provide a single source of truth for DB layer, models, and schemas.

- [ ] **1.1** Scaffold `cartiq-core/` package with Poetry (`pyproject.toml`, `.gitignore`, `CLAUDE.md`)
- [ ] **1.2** Move & deduplicate `database.py` → `cartiq_core/database.py`
- [ ] **1.3** Move `BaseModel` + `generated_id()` → `cartiq_core/models/base.py`
- [ ] **1.4** Move all API-side SQLAlchemy models → `cartiq_core/models/` (product, category, search, user, partner, recommendation, seo)
- [ ] **1.5** Move shared Pydantic schemas → `cartiq_core/schemas/` (common, product)
- [ ] **1.6** Update `cartiq-api` imports to use `cartiq_core.*`
- [ ] **1.7** Update `cartiq-api/pyproject.toml` — add `cartiq-core` as dependency
- [ ] **1.8** Optionally update `cartiq-crawler` to use `cartiq_core.database` + `cartiq_core.models.base`

**Verification:** `cartiq-api` starts cleanly with `uvicorn app.main:app --port 8000`. All existing REST endpoints work.

---

## Phase 2: Create `cartiq-mcp` Package + Token Auth

> **Goal:** Expose core business operations as MCP tools over HTTP/SSE with token-based auth.

- [ ] **2.1** Add `ApiToken` model to `cartiq-core` → `cartiq_core/models/api_token.py`
- [ ] **2.2** Create Alembic migration for `api_tokens` table
- [ ] **2.3** Scaffold `cartiq-mcp/` package (`pyproject.toml`, `.gitignore`, `CLAUDE.md`)
- [ ] **2.4** Implement token auth middleware → `cartiq_mcp/middleware/auth.py`
- [ ] **2.5** Implement **public MCP tools** → `cartiq_mcp/tools/public.py`
  - `search_products` — Full-text + filter search with pagination
  - `get_product` — Product by ID
  - `get_product_by_slug` — Product by URL slug
  - `list_categories` — All categories
  - `get_category` — Category with products
  - `get_recommendations` — Top-rated products
- [ ] **2.6** Implement **admin MCP tools** → `cartiq_mcp/tools/admin.py`
  - `manage_domain` — Enable/disable/toggle crawler domain
  - `get_crawl_status` — Crawl/parse log status
  - `generate_seo_landing` — AI-generated buying guide
  - `generate_sitemap` — All dynamic URLs for sitemap
- [ ] **2.7** Implement MCP server entry point → `cartiq_mcp/server.py` (HTTP/SSE transport)
- [ ] **2.8** Add token management REST endpoints → `cartiq-api/app/routers/v1/mcp_tokens.py`
  - `POST /v1/users/mcp-tokens` — Generate token (plain text returned ONCE)
  - `GET /v1/users/mcp-tokens` — List user's tokens (masked)
  - `DELETE /v1/users/mcp-tokens/{id}` — Revoke token
- [ ] **2.9** Add MCP config endpoint → `cartiq-api/app/routers/v1/mcp_config.py`
  - `GET /v1/users/mcp-config` — Returns platform configs for Claude/Cursor/Continue/OpenWebUI/Windsurf/ChatGPT

**Verification:** MCP server starts on configured port. Inspector can connect with a valid token.

---

## Phase 3: Create `cartiq-agent` Package

> **Goal:** Extract agent orchestration from cartiq-api. Agent uses Ollama MCP + cartiq-mcp tools. cartiq-api dispatches agent tasks via fastworker.

- [ ] **3.1** Scaffold `cartiq-agent/` package (`pyproject.toml`, `.gitignore`, `CLAUDE.md`)
- [ ] **3.2** Move agent factory → `cartiq_agent/agent_factory.py` (add `cartiq` MCP server to options)
- [ ] **3.3** Move agent handlers → `cartiq_agent/handlers.py` (keep as `@task` functions)
- [ ] **3.4** Move session store → `cartiq_agent/session_store.py`
- [ ] **3.5** Move & update skills → `cartiq_agent/skills/` (reference cartiq-mcp tools)
- [ ] **3.6** Move Ollama MCP server → `cartiq_agent/ollama_mcp/`
- [ ] **3.7** Move hooks → `cartiq_agent/hooks/`
- [ ] **3.8** Update system prompts to reference cartiq-mcp tool names
- [ ] **3.9** Wire cartiq-api to cartiq-agent (`pyproject.toml` dep, import changes)
- [ ] **3.10** Remove agent/skills/ollama_mcp/hooks from cartiq-api

**Verification:** `POST /v1/search` starts agent that calls cartiq-mcp. SSE stream delivers progress.

---

## Phase 4: MCP Connect Dashboard + Token Management UI

> **Goal:** Clear user-facing instructions for connecting CartIQ MCP to ChatGPT, Claude, Cursor, etc.

- [ ] **4.1** Create `MCPConnectPanel.vue` — platform tab switcher with copy-paste config blocks
- [ ] **4.2** Integrate `MCPConnectPanel.vue` into `dashboard.astro`
- [ ] **4.3** Create `TokenManager.vue` — token list with generate/revoke in profile
- [ ] **4.4** Integrate `TokenManager.vue` into `profile.astro`

**Verification:** User can generate token, see platform-specific config, copy it, and paste into Claude/Cursor/etc.

---

## Phase 5: Astro UI — Fix Critical Issues

> **Goal:** Make cartiq-astro production-ready by fixing gaps found in audit.

- [ ] **5.1** Create `/tasks/[id].astro` page (SSR, shows task detail with TaskDetailsModal)
- [ ] **5.2** Integrate `Notifications.vue` into `BaseLayout.astro` (global toast notifications)
- [ ] **5.3** Integrate `RealtimeStatus.vue` into `BaseLayout.astro` (SSE connection indicator)
- [ ] **5.4** Integrate `MobileSearchSheet.vue` into `NavBar.vue` (replace redirect to /search)
- [ ] **5.5** Call `realtimeStore.connect()` from `BaseLayout.astro` (enable live SSE updates)
- [ ] **5.6** Fix profile logout — replace non-functional form with `authStore.logout()`
- [ ] **5.7** Switch pages from raw `fetch()` to typed `apiService` (search, dashboard, tasks, profile)

**Verification:** All 7 routes work end-to-end. SSE-connected. Toasts appear. Mobile search sheet works.

---

## Phase 6: Astro UI — SEO & AI-Search Optimization

> **Goal:** Hyper-optimize for search engines and LLM crawlers.

- [ ] **6.1** Add structured data (JSON-LD) to all page types
- [ ] **6.2** Add `llms.txt` and `llms-full.txt` at site root
- [ ] **6.3** Add `<meta name="robots">` directives per page
- [ ] **6.4** Add `rss.xml` / `feed.xml` for AI crawlers
- [ ] **6.5** Add `sitemap-index.xml` with proper priorities
- [ ] **6.6** Add OpenGraph/Twitter cards to all SSG pages
- [ ] **6.7** Add breadcrumb structured data to all dynamic pages
- [ ] **6.8** Add `ImageObject` structured data for product images
- [ ] **6.9** Add FAQ structured data to AI-generated guides
- [ ] **6.10** Performance optimization (preconnect, CSP, lazy loading, critical CSS)

**Verification:** Google Rich Results Test passes. llms.txt readable. Lighthouse SEO > 90.

---

## Phase 7: Astro UI — Agent E-Commerce Experience

> **Goal:** Rich, real-time agent-driven shopping experience with streaming results.

- [ ] **7.1** Agent search streaming UX — live agent steps in search results
- [ ] **7.2** Product comparison view (side-by-side, agent-generated)
- [ ] **7.3** Agent conversation panel (chat history + tool calls visible)
- [ ] **7.4** Search refinement UI (follow-up questions, "narrow by price" buttons)
- [ ] **7.5** Agent task history with conversation summaries
- [ ] **7.6** "Ask CartIQ" floating widget on product/category pages
- [ ] **7.7** Saved searches with price alerts

**Verification:** Real-time agent text streams character-by-character. Follow-up questions work. Widget opens on product pages.

---

## Phase 8: Complete Feature Parity + Deprecate cartiq-ui

> **Goal:** cartiq-astro matches and exceeds all cartiq-ui features.

- [ ] **8.1** Search history chips on `/search` page
- [ ] **8.2** Search tips + empty state panel
- [ ] **8.3** Dashboard stats from real API (`GET /v1/users/stats`)
- [ ] **8.4** Profile settings persisted to backend (`PUT /v1/users/settings`)
- [ ] **8.5** Saved items UI (list, add, remove)
- [ ] **8.6** Category page filters + sorting
- [ ] **8.7** Port `useResponsive` composable from cartiq-ui
- [ ] **8.8** Delete `cartiq-ui/` package

**Verification:** Side-by-side parity check. All features in Astro version.

---

## Phase 9: Cleanup & Polish

> **Goal:** Remove legacy code, update documentation, finalize.

- [ ] **9.1** Remove Jinja2 template routes from cartiq-api
- [ ] **9.2** Update root `README.md` with new architecture + MCP section
- [ ] **9.3** Update root `docs/` (architecture, status, roadmap)
- [ ] **9.4** Update root `.gitignore` for new packages
- [ ] **9.5** Optional: monorepo tooling (Poetry workspace / Makefile)

**Verification:** Clean project. All docs current. No dead code.

---

## Package Summary

| Package | New/Existing | Purpose | Port |
|---------|-------------|---------|------|
| `cartiq-core` | **New** | Shared DB, models, schemas | — |
| `cartiq-mcp` | **New** | MCP tool server (HTTP/SSE) | 8002 |
| `cartiq-agent` | **New** | Claude SDK orchestration + skills | — (fastworker) |
| `cartiq-api` | Existing | FastAPI REST + SSE + auth + queue | 8000 |
| `cartiq-astro` | Existing | Astro SSR/SSG frontend | 4321 / 3000 |
| `cartiq-crawler` | Existing | Web crawler + LLM parsing | 8001 |
| `cartiq-ui` | To delete | Deprecated Vue SPA | — |

---

## Dependency Graph (After Refactor)

```
cartiq-core (zero internal deps)
    ▲
    ├── cartiq-mcp (depends on cartiq-core + mcp SDK + httpx)
    ├── cartiq-api (depends on cartiq-core + cartiq-agent + fastapi + fastworker + redis + NNG)
    ├── cartiq-agent (depends on cartiq-core + cartiq-mcp + claude-agent-sdk + mcp SDK)
    └── cartiq-crawler (optionally: cartiq-core for db/base model)
```
