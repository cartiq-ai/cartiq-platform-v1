from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_
from sqlalchemy.orm import selectinload
from typing import Optional, List

from cartiq_core.database import get_db
from cartiq_core.models.user import User
from cartiq_core.models.product import Product, ProductCategory
from cartiq_core.models.category import Category
from schemas.search import ProductResponse, SearchFilters
from cartiq_core.schemas.common import PaginatedResponse
from .auth import get_current_user

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=PaginatedResponse)
async def get_products(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, description="Search term"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    category: Optional[str] = Query(None, description="Category name"),
    brand: Optional[str] = Query(None, description="Brand name"),
    min_rating: Optional[float] = Query(None, ge=0, le=5),
    sort_by: str = Query("relevance", regex="^(relevance|price_asc|price_desc|rating|name)$"),
    in_stock_only: bool = Query(False),
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get products with filtering and pagination"""
    try:
        # Calculate offset
        offset = (page - 1) * per_page

        # Build query
        query = select(Product).options(
            selectinload(Product.category)
        )

        # Apply filters
        filters = []

        if search:
            filters.append(
                or_(
                    Product.name.ilike(f"%{search}%"),
                    Product.description.ilike(f"%{search}%"),
                    Product.brand.ilike(f"%{search}%")
                )
            )

        if min_price is not None:
            filters.append(Product.price >= min_price)

        if max_price is not None:
            filters.append(Product.price <= max_price)

        if category:
            # Join with category table
            query = query.join(ProductCategory).join(Category)
            filters.append(Category.name.ilike(f"%{category}%"))

        if brand:
            filters.append(Product.brand.ilike(f"%{brand}%"))

        if min_rating is not None:
            filters.append(Product.rating >= min_rating)

        if in_stock_only:
            filters.append(Product.availability == True)

        if filters:
            query = query.where(and_(*filters))

        # Apply sorting
        if sort_by == "price_asc":
            query = query.order_by(Product.price.asc())
        elif sort_by == "price_desc":
            query = query.order_by(Product.price.desc())
        elif sort_by == "rating":
            query = query.order_by(Product.rating.desc())
        elif sort_by == "name":
            query = query.order_by(Product.name.asc())
        # Default: relevance (by id for now)
        else:
            query = query.order_by(Product.id.desc())

        # Get total count (before pagination)
        count_query = select(Product)
        if filters:
            count_query = count_query.where(and_(*filters))
        count_result = await db.execute(count_query)
        total = len(count_result.scalars().all())

        # Apply pagination
        query = query.offset(offset).limit(per_page)

        # Execute query
        result = await db.execute(query)
        products = result.scalars().all()

        # Convert to response format
        product_responses = [
            ProductResponse(
                id=product.id,
                name=product.name,
                price=product.price,
                currency=product.currency,
                image_url=product.image_url,
                description=product.description,
                url=product.url,
                rating=product.rating,
                reviews_count=product.reviews_count,
                category=product.category.name if product.category else None,
                brand=product.brand,
                availability=product.availability
            )
            for product in products
        ]

        # Calculate pagination info
        total_pages = (total + per_page - 1) // per_page
        has_next = page < total_pages
        has_prev = page > 1

        return PaginatedResponse(
            items=product_responses,
            total=total,
            page=page,
            per_page=per_page,
            total_pages=total_pages,
            has_next=has_next,
            has_prev=has_prev
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get products: {str(e)}"
        )

@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get product details"""
    try:
        # Get product with category
        query = select(Product).options(
            selectinload(Product.category)
        ).where(Product.id == product_id)

        result = await db.execute(query)
        product = result.scalar_one_or_none()

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        return ProductResponse(
            id=product.id,
            name=product.name,
            price=product.price,
            currency=product.currency,
            image_url=product.image_url,
            description=product.description,
            url=product.url,
            rating=product.rating,
            reviews_count=product.reviews_count,
            category=product.category.name if product.category else None,
            brand=product.brand,
            availability=product.availability
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get product: {str(e)}"
        )

@router.get("/recommendations", response_model=List[ProductResponse])
async def get_recommendations(
    limit: int = Query(10, ge=1, le=50),
    category: Optional[str] = Query(None),
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get product recommendations"""
    try:
        query = select(Product).options(
            selectinload(Product.category)
        ).order_by(
            Product.rating.desc(),
            Product.reviews_count.desc()
        ).limit(limit)

        if category:
            query = query.join(ProductCategory).join(Category).where(
                Category.name.ilike(f"%{category}%")
            )

        result = await db.execute(query)
        products = result.scalars().all()

        return [
            ProductResponse(
                id=product.id,
                name=product.name,
                price=product.price,
                currency=product.currency,
                image_url=product.image_url,
                description=product.description,
                url=product.url,
                rating=product.rating,
                reviews_count=product.reviews_count,
                category=product.category.name if product.category else None,
                brand=product.brand,
                availability=product.availability
            )
            for product in products
        ]

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get recommendations: {str(e)}"
        )


@router.get("/by-slug/{slug}", response_model=ProductResponse)
async def get_product_by_slug(
    slug: str,
    db: AsyncSession = Depends(get_db)
):
    """Get product by slug (public, no auth required)"""
    try:
        query = select(Product).options(
            selectinload(Product.category)
        ).where(Product.slug == slug)

        result = await db.execute(query)
        product = result.scalar_one_or_none()

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        return ProductResponse(
            id=product.id,
            name=product.name,
            price=product.price,
            currency=product.currency,
            image_url=product.image_url,
            description=product.description,
            url=product.url,
            rating=product.rating,
            reviews_count=product.reviews_count,
            category=product.category.name if product.category else None,
            brand=product.brand,
            availability=product.availability
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get product: {str(e)}"
        )