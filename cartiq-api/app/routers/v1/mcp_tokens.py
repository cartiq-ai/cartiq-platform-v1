"""MCP API token management endpoints."""

import hashlib
import secrets

from fastapi import APIRouter, HTTPException, Depends, status, Body
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from cartiq_core.database import get_db
from cartiq_core.models.user import User
from cartiq_core.models.api_token import ApiToken
from schemas.common import APIResponse
from .auth import get_current_user

router = APIRouter(prefix="/users/mcp-tokens", tags=["mcp-tokens"])


class CreateTokenRequest(BaseModel):
    name: str = "My Token"
    scope: str = "public"


@router.get("")
async def list_tokens(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """List the user's MCP API tokens (masked)."""
    result = await db.execute(
        select(ApiToken).where(
            ApiToken.user_id == current_user.id,
            ApiToken.is_active == True,
        ).order_by(ApiToken.created_at.desc())
    )
    tokens = result.scalars().all()

    return [
        {
            "id": t.id,
            "name": t.name,
            "prefix": t.prefix,
            "scope": t.scope.value,
            "created_at": t.created_at.isoformat() if t.created_at else None,
            "last_used_at": t.last_used_at.isoformat() if t.last_used_at else None,
            "expires_at": t.expires_at.isoformat() if t.expires_at else None,
        }
        for t in tokens
    ]


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_token(
    body: CreateTokenRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Generate a new MCP API token. The plain token is returned ONCE."""
    raw, token_hash, prefix = ApiToken.generate_token()

    api_token = ApiToken(
        user_id=current_user.id,
        name=body.name,
        token_hash=token_hash,
        prefix=prefix,
        scope=body.scope if body.scope in ("public", "admin") else "public",
    )
    db.add(api_token)
    await db.commit()

    return {
        "id": api_token.id,
        "name": api_token.name,
        "token": raw,
        "prefix": prefix,
        "scope": api_token.scope.value,
        "message": "Store this token securely. It will not be shown again.",
    }


@router.delete("/{token_id}", response_model=APIResponse)
async def revoke_token(
    token_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Revoke (soft-delete) an MCP API token."""
    result = await db.execute(
        select(ApiToken).where(
            ApiToken.id == token_id,
            ApiToken.user_id == current_user.id,
        )
    )
    api_token = result.scalar_one_or_none()

    if not api_token:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Token not found",
        )

    api_token.is_active = False
    await db.commit()

    return APIResponse(message="Token revoked successfully")
