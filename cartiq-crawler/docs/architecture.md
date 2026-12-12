# CartIQ Crawler Architecture

## Overview

CartIQ Crawler is a web crawling and data extraction system for e-commerce domains. It discovers URLs via sitemap parsing, renders JavaScript-heavy sites with Playwright, and uses local LLMs to classify pages and extract structured product data. The system uses a brokerless task queue (FastQueue) with the immediate ACK pattern for reliable distributed processing.

## System Components

### 1. Core API (FastAPI)

RESTful endpoints for managing domains, URLs, and monitoring crawl operations.

- Domain management (activation/deactivation, settings)
- URL management and tracking
- Crawl and parser log retrieval
- Job queue monitoring
- Health check and metrics endpoints

### 2. Database Layer (SQLAlchemy)

Async SQLAlchemy ORM with SQLite (dev) and PostgreSQL (prod) support.

**Models:**
- **Domain**: E-commerce domains to crawl
- **DomainSettings**: Rate limiting and frequency settings per domain
- **URL**: Individual URLs (sitemaps or pages) with classification metadata
- **CrawlLog**: Crawl attempt records with compressed content
- **ParserLog**: Parsing operation records with extracted data

### 3. Worker System (FastQueue)

Brokerless task queue using NNG surveyor-respondent pattern with immediate ACK to prevent message drops. Replaces the previous ARQ/Redis queue.

**Worker Flow:**
```
FastAPI ──enqueue──► FastQueue Service ──survey──► Worker(s)
                          │
                    Worker receives task
                          │
                    Immediate ACK sent
                          │
                    Background execution
```

**Worker Functions:**
- **scan_urls_for_crawl**: Periodically scans for URLs needing crawl based on frequency settings
- **crawl_url**: Fetches URL content, creates crawl logs (aiohttp first, Playwright fallback)
- **parse_url**: Classifies content via LLM, routes to appropriate parser
- **cleanup_old_logs**: Removes old log entries to manage database size

**FastQueue Reliability:**
- Immediate ACK pattern — worker acknowledges receipt before processing
- Client timeout: 5s (expects immediate ACCEPTED/REJECTED response)
- Tasks get ACCEPTED, REJECTED, or FAILURE status immediately
- Background execution without blocking message reception

### 4. Services

| Service | Purpose |
|---------|---------|
| `sitemap_crawl.py` | Sitemap.xml discovery and URL extraction |
| `javascript_renderer.py` | Playwright-based rendering for SPAs with smart detection (confidence scoring) |
| `browser_pool.py` | Browser instance pool (2–5 instances) with health monitoring and context cleanup |
| `llm_parse.py` | Local GGUF model inference — two-stage: classify (page type) + product_info (extraction) |
| `page_analysis.py` | HTML analysis pipeline |
| `rate_limiter.py` | Redis-based leaky bucket per domain (MINUTE/HOUR/DAY limits) |
| `enhanced_fastqueue_service.py` | Brokerless task queue with immediate ACK pattern |

### 5. Data Flow

1. **Domain Initialization**: Domains loaded from JSON fixtures in `fixtures/domains/`. Settings configured (rate limits, frequencies, JS rendering thresholds). Initial sitemap URLs created.

2. **URL Discovery**: Sitemap crawler processes sitemap.xml files. URLs extracted and stored. All URLs start unclassified (`content_category = NULL`).

3. **Crawl Scheduling**: Scanner checks for URLs needing crawl based on frequency. Respects domain-specific rate limits (Redis leaky bucket).

4. **Content Crawling**: aiohttp fetches static HTML. Playwright renders JS-heavy pages when SPA detection score > threshold (default 60). Content compressed (zlib) and stored in crawl logs.

5. **LLM Classification**: Local GGUF model classifies content type (sitemap/product/category/homepage/blog/other). URLs marked with `content_category` and confidence score (0–100).

6. **Content Parsing**: Based on classification, content routed to appropriate parser:
   - **Sitemap**: Discover more URLs
   - **Product**: Extract structured product information via LLM
   - **Other**: Classification only, no further parsing

## Technology Stack

- **Framework**: FastAPI (Python 3.12)
- **Database**: SQLAlchemy async ORM (SQLite dev, PostgreSQL prod via asyncpg)
- **Task Queue**: FastQueue (NNG surveyor-respondent, brokerless)
- **HTTP Client**: aiohttp (static) + Playwright (JS-heavy)
- **LLM**: llama-cpp-python with local GGUF models (TinyLlama default)
- **Rate Limiting**: Redis (leaky bucket, atomic Lua scripts)
- **Template Engine**: Jinja2
- **Containerization**: Docker multi-stage build with PM2 + PgBouncer

## Data Model Relationships

```
Domain 1 ────► Many DomainSettings
Domain 1 ────► Many URLs
URL 1 ────► Many CrawlLogs
URL 1 ────► Many ParserLogs
URL 1 ────► 1 Last CrawlLog (FK)
URL 1 ────► 1 Last ParserLog (FK)
```
