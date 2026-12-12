"""Category API endpoints."""

from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from typing import Optional, List

from cartiq_core.database import get_db
from cartiq_core.models.category import Category
from cartiq_core.models.product import Product, ProductCategory
from schemas.search import ProductResponse

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("")
async def list_categories(db: AsyncSession = Depends(get_db)):
    """List all categories."""
    result = await db.execute(select(Category).order_by(Category.name))
    categories = result.scalars().all()
    return [
        {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description}
        for c in categories
    ]


@router.get("/{slug}")
async def get_category_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    """Get category detail with products (public, no auth)."""
    result = await db.execute(select(Category).where(Category.slug == slug))
    category = result.scalar_one_or_none()

    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Category not found"
        )

    products_result = await db.execute(
        select(Product)
        .join(ProductCategory)
        .where(ProductCategory.category_id == category.id)
        .options(selectinload(Product.category))
        .limit(50)
    )
    products = products_result.scalars().all()

    return {
        "id": category.id,
        "name": category.name,
        "slug": category.slug,
        "description": category.description,
        "products": [
            ProductResponse(
                id=p.id, name=p.name, price=p.price, currency=p.currency,
                image_url=p.image_url, description=p.description, url=p.url,
                rating=p.rating, reviews_count=p.reviews_count,
                category=category.name, brand=p.brand, availability=p.availability,
            )
            for p in products
        ],
    }
