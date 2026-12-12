from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional
from cartiq_core.database import get_db
from cartiq_core.models.user import User, UserSavedItem
from cartiq_core.models.recommendation import Recommendation
from cartiq_core.models.search import Search
from cartiq_core.models.product import Product
from fastapi import Request

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

@router.get("")
async def get_recommendations(
    request: Request,
    locale: str = Query("en-SG", description="Locale for recommendations"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=50, description="Items per page"),
    db: AsyncSession = Depends(get_db)
):
    """Get recommended products based on user preferences or locale"""
    offset = (page - 1) * per_page
    user = request.state.user

    if user:
        # Get user-specific recommendations
        recommendations_query = select(Recommendation).options(
            selectinload(Recommendation.search).selectinload(Search.products)
        ).where(
            Recommendation.user_id == user.id,
            Recommendation.is_deleted == False
        ).order_by(Recommendation.created_at.desc()).offset(offset).limit(per_page)
        
        recommendations_result = await db.execute(recommendations_query)
        recommendations = recommendations_result.scalars().all()
        
        # Get total count for pagination
        count_query = select(func.count()).select_from(Recommendation).where(
            Recommendation.user_id == user.id,
            Recommendation.is_deleted == False
        )
        total_count = await db.scalar(count_query)
        
        products = []
        for rec in recommendations:
            if rec.search and rec.search.products:
                for product in rec.search.products:
                    products.append({
                        "title": product.name,
                        "description": product.description,
                        "image_url": product.image_url,
                        "source_url": product.url,
                        "price": product.price,
                        "brand": product.brand
                    })
    else:
        # Get recently saved products at locale level
        saved_items_query = select(UserSavedItem).options(
            selectinload(UserSavedItem.product),
            selectinload(UserSavedItem.user).selectinload(User.settings)
        ).where(
            User.settings.has(locale=locale),
            UserSavedItem.is_deleted == False
        ).order_by(UserSavedItem.created_at.desc()).offset(offset).limit(per_page)
        
        saved_items_result = await db.execute(saved_items_query)
        saved_items = saved_items_result.scalars().all()
        
        # Get total count for pagination
        count_query = select(func.count()).select_from(UserSavedItem).join(
            User, UserSavedItem.user_id == User.id
        ).join(
            User.settings
        ).where(
            User.settings.has(locale=locale),
            UserSavedItem.is_deleted == False
        )
        total_count = await db.scalar(count_query)
        
        products = []
        for item in saved_items:
            if item.product:
                products.append({
                    "title": item.product.name,
                    "description": item.product.description,
                    "image_url": item.product.image_url,
                    "source_url": item.product.url,
                    "price": item.product.price,
                    "brand": item.product.brand
                })
    
    return {
        "products": products,
        "pagination": {
            "total": total_count,
            "page": page,
            "per_page": per_page,
            "total_pages": (total_count + per_page - 1) // per_page
        }
    }

@router.get("/queries")
async def get_example_queries():
    """Get example queries"""
    return {"queries":[
        {
            "icon": "💺",
            "title": "Ergonomic Office Chair",
            "description": "Find the perfect chair for long work hours with lumbar support",
            "query": "I'm looking for a comfortable office chair that's ergonomic and has good lumbar support. It should be suitable for long hours of work and have adjustable height and armrests. My budget is around $300."
        },
        {
            "icon": "💻",
            "title": "Development Laptop",
            "description": "Powerful laptop for coding with great performance",
            "query": "I need a new laptop for software development. It should have at least 16GB RAM, a good processor, and a comfortable keyboard. I prefer Windows OS and need good battery life. My budget is around $1500."
        },
        {
            "icon": "👟",
            "title": "Running Shoes",
            "description": "Comfortable running shoes for flat feet",
            "query": "I'm looking for a pair of running shoes that are comfortable for long distances. I have flat feet and need good arch support. I prefer a lightweight design and my budget is around $120."
        },
        {
            "icon": "☕",
            "title": "Office Coffee Maker",
            "description": "Reliable coffee maker for your workspace",
            "query": "I need a new coffee maker for my office. It should be able to make at least 10 cups, have a timer function, and be easy to clean. I prefer a thermal carafe and my budget is around $100."
        }
    ]}
    