"""Sitemap and dynamic URL endpoints for SEO."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from cartiq_core.database import get_db
from cartiq_core.models.product import Product
from cartiq_core.models.search import Search
from cartiq_core.models.category import Category

router = APIRouter(prefix="/sitemap", tags=["sitemap"])


@router.get("/dynamic-urls")
async def get_dynamic_urls(db: AsyncSession = Depends(get_db)):
    """Return all public slugs for Astro SSG getStaticPaths()."""
    result_products = await db.execute(
        select(Product.slug, Product.name, Product.description, Product.price,
               Product.currency, Product.image_url, Product.brand, Product.rating,
               Product.reviews_count, Product.availability, Product.url)
    )
    products = []
    for row in result_products.all():
        products.append({
            "slug": row[0], "name": row[1], "description": row[2],
            "price": row[3], "currency": row[4], "image_url": row[5],
            "brand": row[6], "rating": row[7], "reviews_count": row[8],
            "availability": row[9], "url": row[10],
        })

    result_searches = await db.execute(
        select(Search.slug, Search.query).where(Search.user_id.is_(None))
    )
    searches = [{"slug": row[0], "query": row[1]} for row in result_searches.all()]

    result_categories = await db.execute(
        select(Category.slug, Category.name, Category.description)
    )
    categories = [{"slug": row[0], "name": row[1], "description": row[2]} for row in result_categories.all()]

    return {"products": products, "searches": searches, "categories": categories}
