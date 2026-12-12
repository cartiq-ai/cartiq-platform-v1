from fastapi import APIRouter, Request, Depends, HTTPException, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from sqlalchemy.orm import selectinload, joinedload

from cartiq_core.models.user import User, UserSettings, UserSavedItem
from cartiq_core.database import get_db
from cartiq_core.models.search import Search
from cartiq_core.models.recommendation import Recommendation
from cartiq_core.models.category import Category
from cartiq_core.models.product import ProductCategory, Product

from .auth import get_current_user, require_user

router = APIRouter(prefix="/user", tags=["user"])
templates = Jinja2Templates(directory="templates")

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Personalized homepage for logged-in users"""
    # Get recent searches with products
    recent_searches_query = select(Search).options(
        selectinload(Search.products)
    ).where(
        Search.user_id == user.id,
        Search.is_deleted == False
    ).order_by(Search.created_at.desc()).limit(5)
    
    recent_searches_result = await db.execute(recent_searches_query)
    recent_searches = recent_searches_result.scalars().all()
    
    # Get recent saved items with products
    saved_items_query = select(UserSavedItem).options(
        selectinload(UserSavedItem.product),
        selectinload(UserSavedItem.search)
    ).where(
        UserSavedItem.user_id == user.id
    ).order_by(UserSavedItem.created_at.desc()).limit(8)
    
    saved_items_result = await db.execute(saved_items_query)
    saved_items = saved_items_result.scalars().all()
    
    # Get personalized recommendations
    recommendations_query = select(Recommendation).options(
        selectinload(Recommendation.search).selectinload(Search.products)
    ).where(
        Recommendation.user_id == user.id
    ).order_by(Recommendation.created_at.desc()).limit(6)
    
    recommendations_result = await db.execute(recommendations_query)
    recommendations = recommendations_result.scalars().all()
    
    # Get user statistics
    total_searches_query = select(func.count()).select_from(Search).where(
        Search.user_id == user.id,
        Search.is_deleted == False
    )
    total_searches = await db.scalar(total_searches_query)
    
    total_saved_items_query = select(func.count()).select_from(UserSavedItem).where(
        UserSavedItem.user_id == user.id
    )
    total_saved_items = await db.scalar(total_saved_items_query)
    
    # Get user's most active categories based on saved items
    category_query = select(
        Category,
        func.count(UserSavedItem.id).label('item_count')
    ).join(
        ProductCategory, Category.id == ProductCategory.category_id
    ).join(
        Product, ProductCategory.product_id == Product.id
    ).join(
        UserSavedItem, Product.id == UserSavedItem.product_id
    ).where(
        UserSavedItem.user_id == user.id
    ).group_by(
        Category.id
    ).order_by(
        func.count(UserSavedItem.id).desc()
    ).limit(5)
    
    category_result = await db.execute(category_query)
    top_categories = category_result.all()
    
    return templates.TemplateResponse(
        "user/dashboard.html",
        {
            "request": request,
            "user": user,
            "recent_searches": recent_searches,
            "saved_items": saved_items,
            "recommendations": recommendations,
            "stats": {
                "total_searches": total_searches,
                "total_saved_items": total_saved_items,
                "top_categories": top_categories
            }
        }
    )

@router.get("/search-history", response_class=HTMLResponse)
async def search_history(
    request: Request,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
    page: int = 1,
    per_page: int = 10
):
    """User's search history page with pagination"""
    # Calculate offset
    offset = (page - 1) * per_page
    
    # Get total count of searches
    count_query = select(func.count()).select_from(Search).where(
        Search.user_id == user.id,
        Search.is_deleted == False
    )
    total_count = await db.scalar(count_query)
    
    # Get paginated search history with products eagerly loaded
    query = select(Search).options(
        selectinload(Search.products)
    ).where(
        Search.user_id == user.id,
        Search.is_deleted == False
    ).order_by(Search.created_at.desc()).offset(offset).limit(per_page)
    
    result = await db.execute(query)
    searches = result.scalars().all()
    
    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page
    
    return templates.TemplateResponse(
        "user/search_history.html",
        {
            "request": request,
            "user": user,
            "search_history": searches,
            "current_page": page,
            "total_pages": total_pages,
            "per_page": per_page,
            "total_count": total_count
        }
    )

@router.get("/saved-items", response_class=HTMLResponse)
async def saved_items(
    request: Request,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
    page: int = 1,
    per_page: int = 12
):
    """User's saved items gallery with pagination"""
    # Calculate offset
    offset = (page - 1) * per_page
    
    # Get total count of saved items
    count_query = select(func.count()).select_from(UserSavedItem).where(
        UserSavedItem.user_id == user.id
    )
    total_count = await db.scalar(count_query)
    
    # Get paginated saved items with products and searches eagerly loaded
    query = select(UserSavedItem).options(
        selectinload(UserSavedItem.product),
        selectinload(UserSavedItem.search)
    ).where(
        UserSavedItem.user_id == user.id
    ).order_by(UserSavedItem.created_at.desc()).offset(offset).limit(per_page)
    
    result = await db.execute(query)
    saved_items = result.scalars().all()
    
    # Calculate total pages
    total_pages = (total_count + per_page - 1) // per_page
    
    return templates.TemplateResponse(
        "user/saved_items.html",
        {
            "request": request,
            "user": user,
            "saved_items": saved_items,
            "current_page": page,
            "total_pages": total_pages,
            "per_page": per_page,
            "total_count": total_count
        }
    )

@router.get("/settings", response_class=HTMLResponse)
async def settings(
    request: Request,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db)
):
    """User settings page"""
    # Get user settings from database
    query = select(UserSettings).where(UserSettings.user_id == user.id)
    result = await db.execute(query)
    user_settings = result.scalar_one_or_none()
    
    # If no settings exist, create default settings
    if not user_settings:
        user_settings = UserSettings(user_id=user.id)
        db.add(user_settings)
        await db.commit()
        await db.refresh(user_settings)
    
    return templates.TemplateResponse(
        "user/settings.html",
        {
            "request": request,
            "user": user,
            "user_settings": user_settings
        }
    )

@router.post("/settings", response_class=HTMLResponse)
async def update_settings(
    request: Request,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db),
    save_search_history: bool = Form(False),
    personalized_recommendations: bool = Form(False),
    dark_mode: bool = Form(False),
    email_notifications: bool = Form(False),
    push_notifications: bool = Form(False),
    marketing_emails: bool = Form(False),
    profile_visibility: str = Form("private"),
    data_collection: bool = Form(False),
    analytics_tracking: bool = Form(False)
):
    """Update user settings"""
    # Get existing settings
    query = select(UserSettings).where(UserSettings.user_id == user.id)
    result = await db.execute(query)
    user_settings = result.scalar_one_or_none()
    
    if not user_settings:
        user_settings = UserSettings(user_id=user.id)
        db.add(user_settings)
    
    # Update settings
    user_settings.save_search_history = save_search_history
    user_settings.personalized_recommendations = personalized_recommendations
    user_settings.dark_mode = dark_mode
    user_settings.email_notifications = email_notifications
    user_settings.push_notifications = push_notifications
    user_settings.marketing_emails = marketing_emails
    user_settings.profile_visibility = profile_visibility
    user_settings.data_collection = data_collection
    user_settings.analytics_tracking = analytics_tracking
    
    await db.commit()
    await db.refresh(user_settings)
    
    # Redirect back to settings page with success message
    return RedirectResponse(
        url="/user/settings?success=true",
        status_code=303
    )

@router.post("/saved-items/{saved_item_id}/delete", response_class=RedirectResponse)
async def delete_saved_item(
    saved_item_id: int,
    user: User = Depends(require_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a saved item"""
    # Get the saved item
    query = select(UserSavedItem).where(
        UserSavedItem.id == saved_item_id,
        UserSavedItem.user_id == user.id  # Ensure user owns this item
    )
    result = await db.execute(query)
    saved_item = result.scalar_one_or_none()
    
    if not saved_item:
        raise HTTPException(status_code=404, detail="Saved item not found")
    
    # Delete the saved item
    await db.delete(saved_item)
    await db.commit()
    
    # Redirect back to saved items page with success message
    return RedirectResponse(
        url="/user/saved-items?success=true",
        status_code=303
    ) 