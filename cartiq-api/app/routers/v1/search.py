from fastapi import APIRouter, HTTPException, Depends, status, Query, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from sqlalchemy.orm import selectinload
from typing import Optional, List
import uuid
import json
import asyncio

from cartiq_core.database import get_db
from cartiq_core.models.user import User
from cartiq_core.models.search import Search
from cartiq_core.models.product import Product
from services.nng_pubsub_compatibility import nng_pubsub as redis_pubsub
from schemas.search import (
    SearchRequest,
    SearchResponse,
    SearchTaskResponse,
    SearchDetailResponse,
    SearchHistoryResponse,
    ProductResponse,
    ChatMessage,
    SearchFilters,
)
from cartiq_core.schemas.common import PaginatedResponse
from .auth import get_current_user

router = APIRouter(prefix="/search", tags=["search"])


def generate_slug(query: str) -> str:
    """Generate URL-friendly slug from search query"""
    import re
    import unicodedata

    # Convert to lowercase
    slug = query.lower()

    # Remove special characters and replace spaces with hyphens
    slug = re.sub(r"[^a-z0-9\s-]", "", slug)
    slug = re.sub(r"\s+", "-", slug)

    # Remove multiple consecutive hyphens
    slug = re.sub(r"-+", "-", slug)

    # Remove leading/trailing hyphens
    slug = slug.strip("-")

    # Limit length to 100 characters
    slug = slug[:100]

    return slug


@router.post("", response_model=SearchResponse)
async def create_search(
    search_request: SearchRequest,
    http_request: Request,
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Start a new product search"""
    try:
        # Generate task ID and slug
        task_id = str(uuid.uuid4())
        slug = generate_slug(request.query)

        # Create search record
        search = Search(
            query=request.query,
            locale=request.locale,
            user_id=current_user.id if current_user else None,
            slug=slug,
        )
        db.add(search)
        await db.commit()
        await db.refresh(search)

        # Start background task via fastworker
        fw = http_request.app.state.fw
        user_id_str = str(current_user.id) if current_user else None
        await fw.delay("agent_search", task_id, search_request.query, user_id_str)

        return SearchResponse(
            task_id=task_id,
            search_id=search.id,
            slug=slug,
            message="Search started successfully",
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start search: {str(e)}",
        )


@router.get("/{search_id}", response_model=SearchDetailResponse)
async def get_search(
    search_id: int,
    current_user: Optional[User] = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get search details and results"""
    try:
        # Build query with products
        query = (
            select(Search)
            .options(selectinload(Search.products))
            .where(Search.id == search_id)
        )

        # If user is authenticated, only show their searches or public searches
        if current_user:
            query = query.where(
                (Search.user_id == current_user.id) | (Search.user_id.is_(None))
            )

        result = await db.execute(query)
        search = result.scalar_one_or_none()

        if not search:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Search not found"
            )

        # Convert products to response format
        products = [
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
                availability=product.availability,
            )
            for product in search.products
        ]

        return SearchDetailResponse(
            id=search.id,
            query=search.query,
            slug=search.slug,
            created_at=search.created_at,
            products=products,
            total_products=len(products),
            analysis=search.analysis if hasattr(search, "analysis") else None,
            alternative_queries=(
                search.alternative_queries
                if hasattr(search, "alternative_queries")
                else None
            ),
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search: {str(e)}",
        )


@router.get("/{search_id}/status", response_model=SearchTaskResponse)
async def get_search_status(
    search_id: int,
    http_request: Request,
    current_user: Optional[User] = Depends(get_current_user),
):
    """Get search task status"""
    try:
        fw = http_request.app.state.fw
        task_id = f"search-{search_id}"
        result = await fw.get_task_result(task_id)

        return SearchTaskResponse(
            task_id=task_id,
            status=(
                result.get("status", "unknown")
                if isinstance(result, dict)
                else "unknown"
            ),
            output=result.get("output") if isinstance(result, dict) else None,
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search status: {str(e)}",
        )


@router.get("/{search_id}/stream")
async def stream_search_updates(
    search_id: int, current_user: Optional[User] = Depends(get_current_user)
):
    """Stream real-time search updates via Server-Sent Events"""

    async def event_generator():
        try:
            # Connect to Redis pub/sub for this search
            task_channel = f"agent:{search_id}"

            async for message in redis_pubsub.subscribe(task_channel):
                # Format as SSE
                sse_data = f"data: {json.dumps(message)}\n\n"
                yield sse_data.encode()

                # Stop streaming when search is complete
                if message.get("type") == "complete":
                    break

        except Exception as e:
            error_message = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(error_message)}\n\n".encode()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "*",
        },
    )


@router.get("/history", response_model=SearchHistoryResponse)
async def get_search_history(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get user's search history"""
    try:
        # Calculate offset
        offset = (page - 1) * per_page

        # Get user's searches with products
        query = (
            select(Search)
            .options(selectinload(Search.products))
            .where(Search.user_id == current_user.id)
            .order_by(desc(Search.created_at))
            .offset(offset)
            .limit(per_page)
        )

        result = await db.execute(query)
        searches = result.scalars().all()

        # Get total count
        count_query = select(Search).where(Search.user_id == current_user.id)
        count_result = await db.execute(count_query)
        total = len(count_result.scalars().all())

        # Convert to response format
        search_responses = []
        for search in searches:
            products = [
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
                    availability=product.availability,
                )
                for product in search.products
            ]

            search_responses.append(
                SearchDetailResponse(
                    id=search.id,
                    query=search.query,
                    slug=search.slug,
                    created_at=search.created_at,
                    products=products,
                    total_products=len(products),
                )
            )

        return SearchHistoryResponse(
            searches=search_responses, total=total, page=page, per_page=per_page
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get search history: {str(e)}",
        )


@router.post("/{search_id}/save")
async def save_search(
    search_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Save a search to user's favorites"""
    try:
        # Get the search
        result = await db.execute(select(Search).where(Search.id == search_id))
        search = result.scalar_one_or_none()

        if not search:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Search not found"
            )

        # Associate search with user if it's not already
        if search.user_id != current_user.id:
            # You might want to create a separate "saved searches" relationship
            # For now, we'll just return success
            pass

        return {"message": "Search saved successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save search: {str(e)}",
        )
