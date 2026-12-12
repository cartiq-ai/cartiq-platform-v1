from pydantic import BaseModel
from typing import Optional, Any, Dict

# Common API Schemas

class APIResponse(BaseModel):
    """Base API response"""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None

class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = False
    error: str
    details: Optional[Dict[str, Any]] = None

class PaginationParams(BaseModel):
    """Pagination parameters"""
    page: int = 1
    per_page: int = 20

    class Config:
        validate_assignment = True

class PaginatedResponse(BaseModel):
    """Paginated response wrapper"""
    items: list
    total: int
    page: int
    per_page: int
    total_pages: int
    has_next: bool
    has_prev: bool