from fastapi import APIRouter, HTTPException, Depends, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from sqlalchemy.orm import selectinload
from typing import List

from cartiq_core.database import get_db
from cartiq_core.models.user import User, UserSettings as UserSettingsModel, UserSavedItem
from cartiq_core.models.search import Search
from cartiq_core.models.product import Product
from schemas.user import (
    UserProfileResponse, UserProfileUpdate, UserSettings, UserSettingsResponse,
    UserStats, SavedItemResponse, SaveItemRequest, UserSavedItemsResponse
)
from schemas.search import ProductResponse
from cartiq_core.schemas.common import APIResponse
from .auth import get_current_user

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/profile", response_model=UserProfileResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user)
):
    """Get user profile information"""
    return UserProfileResponse.from_orm(current_user)

@router.put("/profile", response_model=UserProfileResponse)
async def update_user_profile(
    profile_update: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user profile"""
    try:
        # Update user fields
        if profile_update.email:
            # Check if email is already taken
            existing_user = await db.execute(
                select(User).where(User.email == profile_update.email, User.id != current_user.id)
            )
            if existing_user.scalar_one_or_none():
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Email already taken"
                )
            current_user.email = profile_update.email

        await db.commit()
        await db.refresh(current_user)

        return UserProfileResponse.from_orm(current_user)

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update profile: {str(e)}"
        )

@router.get("/settings", response_model=UserSettingsResponse)
async def get_user_settings(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user settings"""
    try:
        # Get or create user settings
        result = await db.execute(
            select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
        )
        settings = result.scalar_one_or_none()

        if not settings:
            # Create default settings
            settings = UserSettingsModel(
                user_id=current_user.id,
                locale="en-SG",
                timezone="UTC",
                dark_mode=False,
                email_notifications=True,
                search_suggestions=True,
                save_search_history=True
            )
            db.add(settings)
            await db.commit()
            await db.refresh(settings)

        return UserSettingsResponse.from_orm(settings)

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get settings: {str(e)}"
        )

@router.put("/settings", response_model=UserSettingsResponse)
async def update_user_settings(
    settings_update: UserSettings,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user settings"""
    try:
        # Get existing settings
        result = await db.execute(
            select(UserSettingsModel).where(UserSettingsModel.user_id == current_user.id)
        )
        settings = result.scalar_one_or_none()

        if not settings:
            # Create new settings
            settings = UserSettingsModel(user_id=current_user.id)
            db.add(settings)

        # Update settings
        settings.locale = settings_update.locale
        settings.timezone = settings_update.timezone
        settings.dark_mode = settings_update.dark_mode
        settings.email_notifications = settings_update.email_notifications
        settings.search_suggestions = settings_update.search_suggestions
        settings.save_search_history = settings_update.save_search_history

        await db.commit()
        await db.refresh(settings)

        return UserSettingsResponse.from_orm(settings)

    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update settings: {str(e)}"
        )

@router.get("/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user statistics"""
    try:
        # Get total searches
        search_count_result = await db.execute(
            select(func.count(Search.id)).where(Search.user_id == current_user.id)
        )
        total_searches = search_count_result.scalar() or 0

        # Get total saved items
        saved_items_count_result = await db.execute(
            select(func.count(UserSavedItem.id)).where(UserSavedItem.user_id == current_user.id)
        )
        total_saved_items = saved_items_count_result.scalar() or 0

        # Calculate hours saved (rough estimate)
        hours_saved = total_searches * 0.5  # Assume 30 minutes saved per search

        # Get top categories (simplified - you might want to implement this based on actual product categories)
        top_categories = [
            {"name": "Electronics", "count": 5},
            {"name": "Clothing", "count": 3},
            {"name": "Home & Garden", "count": 2}
        ]

        # Get recent activity (last 5 searches)
        recent_searches_result = await db.execute(
            select(Search).where(
                Search.user_id == current_user.id
            ).order_by(desc(Search.created_at)).limit(5)
        )
        recent_searches = recent_searches_result.scalars().all()

        recent_activity = [
            {
                "type": "search",
                "description": f"Searched for '{search.query}'",
                "timestamp": search.created_at.isoformat()
            }
            for search in recent_searches
        ]

        return UserStats(
            total_searches=total_searches,
            total_saved_items=total_saved_items,
            hours_saved=hours_saved,
            top_categories=top_categories,
            recent_activity=recent_activity
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user stats: {str(e)}"
        )

@router.get("/saved-items", response_model=UserSavedItemsResponse)
async def get_saved_items(
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user's saved items"""
    try:
        # Calculate offset
        offset = (page - 1) * per_page

        # Get saved items with product details
        query = select(UserSavedItem).options(
            selectinload(UserSavedItem.product)
        ).where(
            UserSavedItem.user_id == current_user.id
        ).order_by(
            desc(UserSavedItem.created_at)
        ).offset(offset).limit(per_page)

        result = await db.execute(query)
        saved_items = result.scalars().all()

        # Get total count
        count_query = select(func.count(UserSavedItem.id)).where(
            UserSavedItem.user_id == current_user.id
        )
        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0

        # Convert to response format
        items = []
        for saved_item in saved_items:
            product_response = ProductResponse(
                id=saved_item.product.id,
                name=saved_item.product.name,
                price=saved_item.product.price,
                currency=saved_item.product.currency,
                image_url=saved_item.product.image_url,
                description=saved_item.product.description,
                url=saved_item.product.url,
                rating=saved_item.product.rating,
                reviews_count=saved_item.product.reviews_count,
                category=saved_item.product.category.name if saved_item.product.category else None,
                brand=saved_item.product.brand,
                availability=saved_item.product.availability
            )

            items.append(SavedItemResponse(
                id=saved_item.id,
                product_id=saved_item.product_id,
                search_id=saved_item.search_id,
                created_at=saved_item.created_at,
                notes=saved_item.notes,
                product=product_response
            ))

        return UserSavedItemsResponse(
            items=items,
            total=total,
            page=page,
            per_page=per_page
        )

    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get saved items: {str(e)}"
        )

@router.post("/saved-items", response_model=SavedItemResponse)
async def save_item(
    request: SaveItemRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Save an item to user's collection"""
    try:
        # Check if product exists
        product_result = await db.execute(
            select(Product).where(Product.id == request.product_id)
        )
        product = product_result.scalar_one_or_none()

        if not product:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Product not found"
            )

        # Check if already saved
        existing_result = await db.execute(
            select(UserSavedItem).where(
                UserSavedItem.user_id == current_user.id,
                UserSavedItem.product_id == request.product_id
            )
        )
        existing_item = existing_result.scalar_one_or_none()

        if existing_item:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Item already saved"
            )

        # Create saved item
        saved_item = UserSavedItem(
            user_id=current_user.id,
            product_id=request.product_id,
            search_id=request.search_id,
            notes=request.notes
        )
        db.add(saved_item)
        await db.commit()
        await db.refresh(saved_item)

        # Get the saved item with product details
        saved_item_result = await db.execute(
            select(UserSavedItem).options(
                selectinload(UserSavedItem.product)
            ).where(UserSavedItem.id == saved_item.id)
        )
        saved_item_with_product = saved_item_result.scalar_one()

        # Convert to response format
        product_response = ProductResponse(
            id=saved_item_with_product.product.id,
            name=saved_item_with_product.product.name,
            price=saved_item_with_product.product.price,
            currency=saved_item_with_product.product.currency,
            image_url=saved_item_with_product.product.image_url,
            description=saved_item_with_product.product.description,
            url=saved_item_with_product.product.url,
            rating=saved_item_with_product.product.rating,
            reviews_count=saved_item_with_product.product.reviews_count,
            category=saved_item_with_product.product.category.name if saved_item_with_product.product.category else None,
            brand=saved_item_with_product.product.brand,
            availability=saved_item_with_product.product.availability
        )

        return SavedItemResponse(
            id=saved_item_with_product.id,
            product_id=saved_item_with_product.product_id,
            search_id=saved_item_with_product.search_id,
            created_at=saved_item_with_product.created_at,
            notes=saved_item_with_product.notes,
            product=product_response
        )

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save item: {str(e)}"
        )

@router.delete("/saved-items/{item_id}", response_model=APIResponse)
async def remove_saved_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Remove an item from user's saved collection"""
    try:
        # Get the saved item
        result = await db.execute(
            select(UserSavedItem).where(
                UserSavedItem.id == item_id,
                UserSavedItem.user_id == current_user.id
            )
        )
        saved_item = result.scalar_one_or_none()

        if not saved_item:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Saved item not found"
            )

        # Delete the saved item
        await db.delete(saved_item)
        await db.commit()

        return APIResponse(message="Item removed from saved collection")

    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to remove saved item: {str(e)}"
        )