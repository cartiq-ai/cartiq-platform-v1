import json
import logging

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

router = APIRouter(prefix="/agent", tags=["agent"])
logger = logging.getLogger(__name__)


@router.get("/{session_id}/stream")
async def stream_agent_progress(session_id: str):
    """SSE stream of agent progress for the given session."""
    from services.nng_pubsub_compatibility import nng_pubsub as redis_pubsub

    async def event_generator():
        try:
            async for message in redis_pubsub.subscribe(f"agent:{session_id}"):
                if message.get("type") == "complete":
                    yield f"data: {json.dumps(message)}\n\n"
                    break
                elif message.get("type") == "error":
                    yield f"data: {json.dumps(message)}\n\n"
                    break
                else:
                    yield f"data: {json.dumps(message)}\n\n"
        except Exception as e:
            logger.error("SSE stream error for session %s: %s", session_id, e)
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )


@router.get("/{session_id}")
async def get_session_info(session_id: str):
    """Get information about an agent session."""
    from agents.session_store import get_session_store

    store = get_session_store()
    messages = store.load(session_id)
    return {
        "session_id": session_id,
        "message_count": len(messages),
        "messages": messages,
    }
