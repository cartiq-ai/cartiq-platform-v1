import logging
from typing import Optional

from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload

from cartiq_core.database import AsyncSessionLocal
from cartiq_core.models.product import Product, ProductCategory
from cartiq_core.models.category import Category

logger = logging.getLogger(__name__)


async def search_products(
    query: str,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    category: Optional[str] = None,
    brand: Optional[str] = None,
    min_rating: Optional[float] = None,
    sort_by: str = "relevance",
    in_stock_only: bool = False,
    page: int = 1,
    per_page: int = 20,
) -> dict:
    """Search for products across all e-commerce partners. Supports text search,
    price range, category, brand, and rating filters."""
    async with AsyncSessionLocal() as session:
        query_builder = select(Product).options(selectinload(Product.category))
        filters = []

        filters.append(
            or_(
                Product.name.ilike(f"%{query}%"),
                Product.description.ilike(f"%{query}%"),
                Product.brand.ilike(f"%{query}%"),
            )
        )

        if min_price is not None:
            filters.append(Product.price >= min_price)
        if max_price is not None:
            filters.append(Product.price <= max_price)
        if category:
            query_builder = query_builder.join(ProductCategory).join(Category)
            filters.append(Category.name.ilike(f"%{category}%"))
        if brand:
            filters.append(Product.brand.ilike(f"%{brand}%"))
        if min_rating is not None:
            filters.append(Product.rating >= min_rating)
        if in_stock_only:
            filters.append(Product.availability == True)

        if filters:
            query_builder = query_builder.where(and_(*filters))

        if sort_by == "price_asc":
            query_builder = query_builder.order_by(Product.price.asc())
        elif sort_by == "price_desc":
            query_builder = query_builder.order_by(Product.price.desc())
        elif sort_by == "rating":
            query_builder = query_builder.order_by(Product.rating.desc())
        elif sort_by == "name":
            query_builder = query_builder.order_by(Product.name.asc())
        else:
            query_builder = query_builder.order_by(Product.id.desc())

        offset = (page - 1) * per_page
        query_builder = query_builder.offset(offset).limit(per_page)

        result = await session.execute(query_builder)
        products = result.scalars().all()

        items = []
        for product in products:
            items.append({
                "id": product.id,
                "name": product.name,
                "description": product.description,
                "price": product.price,
                "brand": product.brand,
                "rating": product.rating,
                "reviews_count": product.reviews_count,
                "category": product.category.name if product.category else None,
                "image_url": product.image_url,
                "url": product.url,
                "availability": product.availability,
                "slug": product.slug,
            })

        return {
            "items": items,
            "total": len(items),
            "page": page,
            "per_page": per_page,
        }


async def get_product(product_id: int) -> dict:
    """Get detailed information about a specific product by its ID."""
    async with AsyncSessionLocal() as session:
        query = select(Product).options(selectinload(Product.category)).where(Product.id == product_id)
        result = await session.execute(query)
        product = result.scalar_one_or_none()

        if not product:
            return {"error": "Product not found"}

        return {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "brand": product.brand,
            "rating": product.rating,
            "reviews_count": product.reviews_count,
            "category": product.category.name if product.category else None,
            "image_url": product.image_url,
            "url": product.url,
            "availability": product.availability,
            "slug": product.slug,
            "tags": product.tags.split(",") if product.tags else [],
        }


async def get_product_by_slug(slug: str) -> dict:
    """Get detailed information about a product by its URL slug."""
    async with AsyncSessionLocal() as session:
        query = select(Product).options(selectinload(Product.category)).where(Product.slug == slug)
        result = await session.execute(query)
        product = result.scalar_one_or_none()

        if not product:
            return {"error": "Product not found"}

        return {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "brand": product.brand,
            "rating": product.rating,
            "reviews_count": product.reviews_count,
            "category": product.category.name if product.category else None,
            "image_url": product.image_url,
            "url": product.url,
            "availability": product.availability,
            "slug": product.slug,
            "tags": product.tags.split(",") if product.tags else [],
        }


async def list_categories() -> list[dict]:
    """List all product categories available in CartIQ."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Category).order_by(Category.name))
        categories = result.scalars().all()

        return [
            {
                "id": c.id,
                "name": c.name,
                "slug": c.slug,
                "description": c.description,
                "parent_id": c.parent_id,
            }
            for c in categories
        ]


async def get_category(slug: str) -> dict:
    """Get a category with its products."""
    async with AsyncSessionLocal() as session:
        result = await session.execute(select(Category).where(Category.slug == slug))
        category = result.scalar_one_or_none()

        if not category:
            return {"error": "Category not found"}

        products_result = await session.execute(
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
            "parent_id": category.parent_id,
            "products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "price": p.price,
                    "brand": p.brand,
                    "rating": p.rating,
                    "image_url": p.image_url,
                    "slug": p.slug,
                }
                for p in products
            ],
        }


async def get_recommendations(
    limit: int = 10,
    category: Optional[str] = None,
) -> list[dict]:
    """Get top-rated product recommendations, optionally filtered by category."""
    async with AsyncSessionLocal() as session:
        query = (
            select(Product)
            .options(selectinload(Product.category))
            .order_by(Product.rating.desc(), Product.reviews_count.desc())
        )

        if category:
            query = query.join(ProductCategory).join(Category).where(
                Category.name.ilike(f"%{category}%")
            )

        query = query.limit(limit)

        result = await session.execute(query)
        products = result.scalars().all()

        return [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "price": p.price,
                "brand": p.brand,
                "rating": p.rating,
                "reviews_count": p.reviews_count,
                "category": p.category.name if p.category else None,
                "image_url": p.image_url,
                "url": p.url,
                "availability": p.availability,
                "slug": p.slug,
            }
            for p in products
        ]
