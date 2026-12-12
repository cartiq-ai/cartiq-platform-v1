from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

# Search Schemas

class SearchRequest(BaseModel):
    query: str
    preferences: Optional[str] = None
    locale: str = "en-SG"

class SearchResponse(BaseModel):
    task_id: str
    search_id: int
    slug: str
    message: str

class SearchStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class SearchTaskResponse(BaseModel):
    task_id: str
    status: SearchStatus
    progress: Optional[float] = None
    message: Optional[str] = None
    output: Optional[Dict[str, Any]] = None

class ProductResponse(BaseModel):
    id: int
    name: str
    price: Optional[float] = None
    currency: Optional[str] = None
    image_url: Optional[str] = None
    description: Optional[str] = None
    url: Optional[str] = None
    rating: Optional[float] = None
    reviews_count: Optional[int] = None
    category: Optional[str] = None
    brand: Optional[str] = None
    availability: Optional[bool] = None

    class Config:
        from_attributes = True

class SearchDetailResponse(BaseModel):
    id: int
    query: str
    slug: str
    created_at: datetime
    products: List[ProductResponse]
    total_products: int
    analysis: Optional[Dict[str, Any]] = None
    alternative_queries: Optional[List[str]] = None

    class Config:
        from_attributes = True

class SearchHistoryResponse(BaseModel):
    searches: List[SearchDetailResponse]
    total: int
    page: int
    per_page: int

class ChatMessage(BaseModel):
    id: str
    type: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None

class SearchFilters(BaseModel):
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    categories: Optional[List[str]] = None
    brands: Optional[List[str]] = None
    rating_min: Optional[float] = None
    sort_by: Optional[str] = "relevance"  # relevance, price_asc, price_desc, rating
    in_stock_only: bool = False