from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uuid
from database import get_db
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends
from cartiq_core.models.search import Search, AnonymousUserSearch
from sqlalchemy import select
from fastapi import Path
import re
import unicodedata
from datetime import datetime
from sqlalchemy.orm import selectinload
from sqlalchemy import func

router = APIRouter(prefix="/search", tags=["search"])
templates = Jinja2Templates(directory="templates")


def generate_slug(query: str) -> str:
    """
    Generate a URL-friendly slug from a search query.

    Args:
        query (str): The search query to convert to a slug

    Returns:
        str: A URL-friendly slug
    """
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


@router.post("")
async def create_search_task(request: Request, db: AsyncSession = Depends(get_db)):
    data = await request.json()
    query = data.get("query")

    if not query:
        return {"error": "Query is required"}, 400

    # Create a new search
    search = Search(
        query=query,
        user_id=request.state.user.id if request.state.user else None,
        locale="en-SG",
        slug=generate_slug(query),
    )
    db.add(search)
    await db.commit()
    await db.refresh(search)

    # If this is an anonymous user, create an AnonymousUserSearch entry
    if not request.state.user and request.state.anonymous_user:
        anonymous_search = AnonymousUserSearch(
            search_id=search.id,
            anonymous_user_id=request.state.anonymous_user.id,
            created_at=datetime.utcnow(),
        )
        db.add(anonymous_search)
        await db.commit()

    task_id = search.virtual_id
    fw = request.app.state.fw
    user_id_str = str(request.state.user.id) if request.state.user else None
    await fw.delay("agent_search", task_id, query, user_id_str)

    return {"task_id": task_id, "status": "pending"}


@router.get("/anonymous/history")
async def get_anonymous_search_history(
    request: Request,
    db: AsyncSession = Depends(get_db),
    page: int = 1,
    per_page: int = 10,
):
    """Get search history for anonymous user"""
    if not request.state.anonymous_user:
        return {"error": "No anonymous session found"}, 401

    # Calculate offset
    offset = (page - 1) * per_page

    # Get total count of searches
    count_query = (
        select(func.count())
        .select_from(AnonymousUserSearch)
        .where(AnonymousUserSearch.anonymous_user_id == request.state.anonymous_user.id)
    )
    total_count = await db.scalar(count_query)

    # Get paginated search history
    query = (
        select(AnonymousUserSearch)
        .options(selectinload(AnonymousUserSearch.search))
        .where(AnonymousUserSearch.anonymous_user_id == request.state.anonymous_user.id)
        .order_by(AnonymousUserSearch.created_at.desc())
        .offset(offset)
        .limit(per_page)
    )

    result = await db.execute(query)
    searches = result.scalars().all()

    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page

    return {
        "searches": [search.to_dict() for search in searches],
        "pagination": {
            "total": total_count,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
        },
    }
