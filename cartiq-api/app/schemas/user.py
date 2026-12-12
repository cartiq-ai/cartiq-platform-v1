from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime

# User Schemas

class UserProfileResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    last_active: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserProfileUpdate(BaseModel):
    email: Optional[EmailStr] = None

class UserSettings(BaseModel):
    locale: str = "en-SG"
    timezone: str = "UTC"
    dark_mode: bool = False
    email_notifications: bool = True
    search_suggestions: bool = True
    save_search_history: bool = True

class UserSettingsResponse(UserSettings):
    id: int
    user_id: int

    class Config:
        from_attributes = True

class UserStats(BaseModel):
    total_searches: int
    total_saved_items: int
    hours_saved: float
    top_categories: List[Dict[str, Any]]
    recent_activity: List[Dict[str, Any]]

class SavedItemResponse(BaseModel):
    id: int
    product_id: int
    search_id: Optional[int] = None
    created_at: datetime
    notes: Optional[str] = None
    product: "ProductResponse"

    class Config:
        from_attributes = True

class SaveItemRequest(BaseModel):
    product_id: int
    search_id: Optional[int] = None
    notes: Optional[str] = None

class UserSavedItemsResponse(BaseModel):
    items: List[SavedItemResponse]
    total: int
    page: int
    per_page: int

# Import ProductResponse here to avoid circular imports
from .search import ProductResponse
SavedItemResponse.model_rebuild()