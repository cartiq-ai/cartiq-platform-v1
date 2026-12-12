"""Unified SSE endpoint for real-time updates.

The frontend connects to this single endpoint and receives all events
(filtered by user) via named SSE event types (task_update, search_progress).
"""

import json
import logging
import os

import jwt
from fastapi import APIRouter, Query, HTTPException, status, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from cartiq_core.database import get_db
from cartiq_core.models.user import User

router = APIRouter(tags=["events"])
logger = logging.getLogger(__name__)

from config import SECRET_KEY  # random per process when unset, never a fixed default
ALGORITHM = "HS256"


async def _get_user_from_token(token: str, db: AsyncSession) -> User:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token type"
            )
        email: str = payload.get("sub")
        if email is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload"
            )
        result = await db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found"
            )
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Token expired"
        )
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token"
        )


def _format_sse_event(event_type: str, data: dict) -> str:
    """Format a named SSE event with event: field."""
    return f"event: {event_type}\ndata: {json.dumps(data)}\n\n"


@router.get("/events/stream")
async def events_stream(token: str = Query(...), db: AsyncSession = Depends(get_db)):
    """Unified SSE stream for authenticated users.

    Receives all events for this user via the 'events' broadcast channel
    and sends them as named SSE events that the frontend can filter with
    addEventListener('task_update', ...) and addEventListener('search_progress', ...).
    """
    user = await _get_user_from_token(token, db)
    user_id = str(user.id)

    async def event_generator():
        from services.nng_pubsub_compatibility import nng_pubsub

        try:
            async for message in nng_pubsub.subscribe("events"):
                # Filter: only deliver events for this user
                msg_user_id = message.get("user_id")
                if str(msg_user_id) != user_id:
                    continue

                msg_type = message.get("type")
                if msg_type in ("started", "progress"):
                    # Map agent progress to search_progress named event
                    yield _format_sse_event(
                        "search_progress",
                        {
                            "session_id": message.get("session_id"),
                            "query": message.get("query"),
                            "progress": message.get("text", ""),
                        },
                    )
                elif msg_type in ("complete", "error"):
                    # Map completion to task_update named event
                    yield _format_sse_event(
                        "task_update",
                        {
                            "task_id": message.get("session_id"),
                            "session_id": message.get("session_id"),
                            "status": (
                                "completed" if msg_type == "complete" else "failed"
                            ),
                            "result": message.get("result"),
                            "error": message.get("message"),
                        },
                    )
                else:
                    # Generic event via onmessage handler
                    yield f"data: {json.dumps(message)}\n\n"

        except Exception as e:
            logger.error("SSE stream error for user %s: %s", user_id, e)
            yield _format_sse_event("error", {"message": str(e)})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
