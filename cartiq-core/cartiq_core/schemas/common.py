from pydantic import BaseModel
from typing import Optional, Any, Dict


class APIResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    details: Optional[Dict[str, Any]] = None


class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 20

    class Config:
        validate_assignment = True


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    per_page: int
    total_pages: int
    has_next: bool
    has_prev: bool
