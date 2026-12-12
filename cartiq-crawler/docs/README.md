# CartIQ Crawler Documentation

## Index

| Document | Description |
|----------|-------------|
| [architecture.md](architecture.md) | System architecture, data flow, FastQueue worker design |
| [status.md](status.md) | Current implementation status per module |
| [roadmap.md](roadmap.md) | Planned work and priorities |
| [archive/](archive/) | Historical docs from completed development phases |

## Package Overview

CartIQ Crawler is the web crawling and data extraction component of the CartIQ platform. It discovers URLs via sitemap parsing, renders JavaScript-heavy sites with Playwright, and uses local LLMs (llama-cpp-python) to classify pages and extract structured product data.

**Tech**: Python 3.12, FastAPI, FastQueue/NNG, SQLAlchemy (async), Playwright, llama-cpp-python, Redis.

See [../README.md](../README.md) for quick start and setup instructions.
