import json
import logging
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import httpx
from sqlalchemy import select

from cartiq_core.database import AsyncSessionLocal
from cartiq_core.models.product import Product
from cartiq_core.models.search import Search
from cartiq_core.models.category import Category

logger = logging.getLogger(__name__)

CRAWLER_API_URL = os.getenv("CRAWLER_API_URL", "http://localhost:8001")
ASTRO_CONTENT_DIR = Path(os.getenv("ASTRO_CONTENT_DIR", "../cartiq-astro/src/content/landings"))


async def manage_domain(domain: str, action: str) -> dict:
    """Manage a crawler domain. Action can be: enable, disable, toggle, status."""
    if action == "status":
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(f"{CRAWLER_API_URL}/domain/{domain}")
            resp.raise_for_status()
            return resp.json()

    if action in ("enable", "disable", "toggle"):
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"{CRAWLER_API_URL}/domain/{domain}",
                json={"action": action},
            )
            resp.raise_for_status()
            return resp.json()

    return {"error": f"Unknown action: {action}. Use enable, disable, toggle, or status."}


async def get_crawl_status(domain: Optional[str] = None) -> dict:
    """Get crawler status. Optionally filter by domain."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        if domain:
            resp = await client.get(f"{CRAWLER_API_URL}/logs", params={"domain": domain})
        else:
            resp = await client.get(f"{CRAWLER_API_URL}/logs")
        resp.raise_for_status()
        return resp.json()


async def generate_seo_landing(topic: str, target_keywords: list[str]) -> dict:
    """Generate an SEO-optimized buying guide landing page using the Claude agent.
    Writes output to the Astro content collection."""
    slug = re.sub(r"[^a-z0-9]+", "-", topic.lower()).strip("-")[:80]

    prompt = f"""Write a comprehensive buying guide about: {topic}

Target keywords: {", ".join(target_keywords)}

Format as a Markdown article with frontmatter. Use this exact structure:

---
title: "{topic}: A Complete Buyer's Guide"
description: "Compare the best {topic}. Expert reviews, price comparisons, and buying tips."
target_keywords:
{chr(10).join(f'  - "{kw}"' for kw in target_keywords)}
products: []
published_at: {datetime.now(timezone.utc).strftime("%Y-%m-%d")}
---

## Introduction
## What to Look For
## Top Picks by Category
## Price Comparison
## How to Use CartIQ to Find the Best {topic}
"""

    try:
        ASTRO_CONTENT_DIR.mkdir(parents=True, exist_ok=True)
        file_path = ASTRO_CONTENT_DIR / f"{slug}.md"
        file_path.write_text(prompt)

        return {
            "slug": slug,
            "file_path": str(file_path),
            "message": f"Landing page stub generated: {slug}. Run the full agent flow via cartiq-api for AI-generated content.",
        }
    except Exception as e:
        logger.error("Failed to generate landing page: %s", e)
        return {"error": str(e)}


async def generate_sitemap() -> dict:
    """Return all public dynamic URLs for sitemap generation."""
    async with AsyncSessionLocal() as session:
        products = await session.execute(
            select(Product.slug, Product.name)
        )
        products_list = [{"slug": row[0], "name": row[1]} for row in products.all()]

        searches = await session.execute(
            select(Search.slug, Search.query).where(Search.user_id.is_(None))
        )
        searches_list = [{"slug": row[0], "query": row[1]} for row in searches.all()]

        categories = await session.execute(
            select(Category.slug, Category.name)
        )
        categories_list = [{"slug": row[0], "name": row[1]} for row in categories.all()]

    return {
        "products": products_list,
        "searches": searches_list,
        "categories": categories_list,
    }
