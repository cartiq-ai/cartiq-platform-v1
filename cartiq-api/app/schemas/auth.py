from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# Authentication Schemas

class LoginRequest(BaseModel):
    email: EmailStr

class LoginResponse(BaseModel):
    message: str
    email: str

class VerifyMagicLinkRequest(BaseModel):
    token: str

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UserResponse"

class RefreshTokenRequest(BaseModel):
    refresh_token: str

class UserResponse(BaseModel):
    id: int
    email: str
    created_at: datetime
    last_active: Optional[datetime] = None

    class Config:
        from_attributes = True