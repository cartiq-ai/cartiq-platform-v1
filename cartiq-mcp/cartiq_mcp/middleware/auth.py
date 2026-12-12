import hashlib
import logging
from datetime import datetime, timezone

from sqlalchemy import select

from cartiq_core.database import AsyncSessionLocal
from cartiq_core.models.api_token import ApiToken, TokenScope

logger = logging.getLogger(__name__)


async def verify_token(token: str) -> dict | None:
    """Validate a Bearer token and return auth context."""
    token_hash = hashlib.sha256(token.encode()).hexdigest()

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(ApiToken).where(
                ApiToken.token_hash == token_hash,
                ApiToken.is_active == True,
            )
        )
        api_token = result.scalar_one_or_none()

    if not api_token:
        return None

    if api_token.expires_at and api_token.expires_at < datetime.now(timezone.utc):
        return None

    api_token.last_used_at = datetime.now(timezone.utc)
    async with AsyncSessionLocal() as session:
        session.add(api_token)
        await session.commit()

    return {
        "sub": f"token:{api_token.id}",
        "user_id": api_token.user_id,
        "scope": api_token.scope.value,
        "token_name": api_token.name,
    }
