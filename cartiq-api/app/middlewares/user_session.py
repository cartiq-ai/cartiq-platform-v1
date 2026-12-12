from starlette.middleware.base import BaseHTTPMiddleware
from routers.auth import get_current_user
from cartiq_core.database import get_db
from cartiq_core.models.user import AnonymousUser
from datetime import datetime
import uuid
from fastapi import Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select

ANONYMOUS_USER_COOKIE_NAME = "session_id"

# Paths that don't need anonymous user tracking
SKIP_PATHS = {
    "/static/",
    "/favicon.ico",
    "/robots.txt",
    "/site.webmanifest",
}

class UserMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Skip anonymous user creation for certain paths
        if any(request.url.path.startswith(path) for path in SKIP_PATHS):
            return await call_next(request)
            
        # Initialize user states to None
        request.state.user = None
        request.state.anonymous_user = None
        
        # Get database session
        async for db in get_db():
            # Get current user
            user = await get_current_user(request, db)
            
            # Handle anonymous user state
            session_id = request.cookies.get(ANONYMOUS_USER_COOKIE_NAME)
            print(f"Anonymous User Session ID: {session_id}")
            
            if not user and not session_id:
                print("Creating new anonymous user")
                # Create new anonymous user
                session_id = str(uuid.uuid4())
                anonymous_user = AnonymousUser(
                    session_id=session_id,
                    created_at=datetime.utcnow(),
                    last_active=datetime.utcnow(),
                    device_info=request.headers.get("user-agent"),
                    ip_address=request.client.host if request.client else None
                )
                db.add(anonymous_user)
                await db.commit()
                request.state.anonymous_user = anonymous_user
            
            elif not user and session_id:
                # Get existing anonymous user
                result = await db.execute(
                    select(AnonymousUser).where(AnonymousUser.session_id == session_id)
                )
                anonymous_user = result.scalar_one_or_none()
                print(f"Anonymous User: {anonymous_user}")
                
                if anonymous_user:
                    # Update last active timestamp
                    anonymous_user.last_active = datetime.utcnow()
                    await db.commit()
                    request.state.anonymous_user = anonymous_user
                else:
                    # Invalid session ID, create new anonymous user
                    session_id = str(uuid.uuid4())
                    anonymous_user = AnonymousUser(
                        session_id=session_id,
                        created_at=datetime.utcnow(),
                        last_active=datetime.utcnow(),
                        device_info=request.headers.get("user-agent"),
                        ip_address=request.client.host if request.client else None
                    )
                    db.add(anonymous_user)
                    await db.commit()
                    request.state.anonymous_user = anonymous_user
            
            # Redirect to login if url begins with /user and there is no user
            if request.url.path.startswith("/user") and not user:
                return RedirectResponse(url="/auth/login")
            
            # Add user to request state
            request.state.user = user
            break
        
        # Process the request and get response
        response = await call_next(request)
        
        # Set cookie if we have an anonymous user
        if request.state.anonymous_user:
            response.set_cookie(
                key=ANONYMOUS_USER_COOKIE_NAME,
                value=request.state.anonymous_user.session_id,
                max_age=30 * 24 * 60 * 60,  # 30 days
                httponly=True,
                samesite="lax",
                path="/"  # Ensure cookie is available for all paths
            )
        
        return response