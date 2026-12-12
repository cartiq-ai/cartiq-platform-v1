from fastapi import APIRouter, Request, Depends, HTTPException, Response, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.security import APIKeyCookie
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from datetime import datetime, timedelta
import secrets
import random
from typing import Optional
from cartiq_core.models.user import User
from cartiq_core.database import get_db
from services.email_service import send_email
from fastapi.templating import Jinja2Templates
from config import BASE_URL, SECRET_KEY
from jose import JWTError, jwt
from fastapi import Body
from pydantic import BaseModel
import traceback
from services.redis_service import redis_service

auth_router = APIRouter(prefix="/auth")
templates = Jinja2Templates(directory="templates")

# Cookie security
COOKIE_NAME = "session_token"
SESSION_EXPIRE_DAYS = 30
JWT_EXPIRE_DAYS = 30
ALGORITHM = "HS256"

# List of fun, positive words to use in slugs
WORDS = [
    "happy", "sunny", "bright", "clever", "swift", "brave", "wise", "calm",
    "kind", "bold", "smart", "quick", "cool", "wild", "free", "pure",
    "true", "real", "good", "best", "fine", "nice", "warm", "soft",
    "loud", "fast", "slow", "high", "deep", "wide", "long", "short"
]

def generate_user_slug() -> str:
    """Generate a random slug by combining two words and a number"""
    word1 = random.choice(WORDS)
    word2 = random.choice(WORDS)
    number = random.randint(100, 999)
    return f"{word1}-{word2}-{number}"

def create_access_token(data: dict, expires_delta: timedelta = None):
    """Create JWT token for user session"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(days=SESSION_EXPIRE_DAYS)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm="HS256")
    return encoded_jwt

async def get_current_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """Get current user from session token"""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        user_id = payload.get("sub")
        if user_id is None:
            return None

        result = await db.execute(
            select(User).filter(User.id == int(user_id))
        )
        user = result.scalar_one_or_none()
        return user
    except JWTError:
        # Delete the invalid cookie
        response = RedirectResponse(url="/auth/login")
        response.delete_cookie(COOKIE_NAME)
        return None
    except Exception:
        traceback.print_exc()
        return None

def generate_magic_link_token() -> str:
    """Generate a secure random token for magic link"""
    return secrets.token_urlsafe(32)

async def create_magic_link(email: str) -> str:
    """Create a new magic link for the given email"""
    token = generate_magic_link_token()
    expires_at = datetime.utcnow() + timedelta(hours=1)  # Link expires in 1 hour
    
    # Store in Redis
    await redis_service.store_magic_link(token, email, expires_at)
    
    return token

@auth_router.get("/login", response_class=HTMLResponse)
async def login_page(
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """Render the login page"""
    # Redirect to dashboard if already logged in
    if current_user:
        return RedirectResponse(url="/dashboard/")
    
    return templates.TemplateResponse(
        request,
        "auth/login.html"
    )

class MagicLinkRequest(BaseModel):
    email: str

@auth_router.post("/login/magic-link")
async def request_magic_link(
    request: Request,
    data: MagicLinkRequest = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """Request a magic link to be sent to the email"""
    try:
        # Create or get user
        result = await db.execute(select(User).filter(User.email == data.email))
        user = result.scalar_one_or_none()
        
        is_new_user = False
        if not user:
            is_new_user = True
            user = User(
                email=data.email,
                slug=generate_user_slug()
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)

        # Create magic link
        token = await create_magic_link(data.email)
        
        # Generate magic link URL
        magic_link_url = f"{BASE_URL}/auth/verify/{token}"
        
        # Send appropriate email based on whether user is new or existing
        if is_new_user:
            # Send welcome email with magic link for new users
            await send_email(
                to_email=data.email,
                subject="Welcome to Cartiq!",
                template="auth/welcome_email.html",
                context={
                    "magic_link_url": magic_link_url,
                    "expires_in": "1 hour"
                }
            )
        else:
            # Send regular magic link email for existing users
            await send_email(
                to_email=data.email,
                subject="Your Login Link for Cartiq",
                template="auth/magic_link_email.html",
                context={
                    "magic_link_url": magic_link_url,
                    "expires_in": "1 hour"
                }
            )
        
        return {
            "message": "Magic link sent! Please check your email.",
            "email": data.email
        }
    
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@auth_router.get("/verify/{token}")
async def verify_magic_link(
    request: Request,
    token: str,
    db: AsyncSession = Depends(get_db)
):
    """Verify magic link token and log user in"""
    try:
        # Get magic link from Redis
        magic_link = await redis_service.get_magic_link(token)
        
        if not magic_link:
            raise HTTPException(status_code=404, detail="Invalid or expired link")
        
        # Check if link is expired
        expires_at = datetime.fromisoformat(magic_link["expires_at"])
        if datetime.utcnow() > expires_at:
            raise HTTPException(status_code=400, detail="Link has expired")
        
        # Check if link has been used
        if magic_link["used_at"]:
            raise HTTPException(status_code=400, detail="Link has already been used")
        
        # Mark link as used
        await redis_service.mark_magic_link_used(token)
        
        # Get user
        result = await db.execute(select(User).filter(User.email == magic_link["email"]))
        user = result.scalar_one()
        
        # Create session token
        access_token = create_access_token(
            data={"sub": str(user.id)},
            expires_delta=timedelta(days=SESSION_EXPIRE_DAYS)
        )
        
        response = RedirectResponse(url="/")
        response.set_cookie(
            key=COOKIE_NAME,
            value=access_token,
            httponly=True,
            secure=True,
            samesite="lax",
            max_age=SESSION_EXPIRE_DAYS * 24 * 3600
        )
        
        return response
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))

@auth_router.get("/logout")
async def logout():
    """Log out user by clearing session cookie"""
    response = RedirectResponse(url="/auth/login")
    response.delete_cookie(COOKIE_NAME)
    return response

# Authentication dependency for protected routes
async def require_user(
    request: Request,
    db: AsyncSession = Depends(get_db)
) -> User:
    """Require authenticated user for protected routes"""
    user = await get_current_user(request, db)
    if not user:
        return RedirectResponse(url="/auth/login")
    return user 