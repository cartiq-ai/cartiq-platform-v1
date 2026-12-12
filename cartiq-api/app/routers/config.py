from fastapi import APIRouter, Depends
from typing import List, Dict
from cartiq_core.models.user import User
from cartiq_core.models.partner import Partner

from cartiq_core.database import get_db
from .auth import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, distinct

router = APIRouter(prefix="/config", tags=["config"])

# Dummy statistics
GLOBAL_STATS = {
    "total_users": 15000,
    "active_users": 8500,
    "total_searches": 250000,
    "total_saved_items": 75000,
    "partner_stats": {
        "amazon": {"total_products": 1000000, "active_deals": 5000},
        "walmart": {"total_products": 800000, "active_deals": 4000},
        "target": {"total_products": 600000, "active_deals": 3000}
    }
}

@router.get("/locales")
async def get_supported_locales(db: AsyncSession = Depends(get_db)):
    """Get all supported locales from partners"""
    query = select(distinct(Partner.locale))
    result = await db.execute(query)
    locales = result.scalars().all()
    
    return {
        "locales": [
            {
                "code": locale,
                "name": locale,  # You might want to add a mapping for display names
                "countries": []  # You might want to add country mapping logic
            }
            for locale in locales
        ]
    }

@router.get("/{locale}/partners")
async def get_partners_by_locale(locale: str, db: AsyncSession = Depends(get_db)):
    """Get supported partners for a specific locale"""
    query = select(Partner).where(Partner.locale == locale)
    result = await db.execute(query)
    partners = result.scalars().all()
    
    if not partners:
        return {"error": "Locale not supported"}
    
    return {
        "locale": locale,
        "partners": [
            {
                "id": partner.slug,
                "name": partner.name,
                "logo_url": partner.logo_url
            }
            for partner in partners
        ]
    }

@router.get("/statistics")
async def get_global_statistics(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get global usage statistics (requires authentication)"""
    return {
        "statistics": GLOBAL_STATS,
        "last_updated": "2024-03-20T00:00:00Z"  # Dummy timestamp
    } 