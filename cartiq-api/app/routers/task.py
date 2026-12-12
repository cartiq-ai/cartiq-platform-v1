from fastapi import APIRouter, Request
from fastapi.responses import StreamingResponse
import json
import logging
from services.nng_pubsub_compatibility import nng_pubsub as redis_pubsub

router = APIRouter(prefix="/task", tags=["task"])
logger = logging.getLogger(__name__)


@router.get("/{task_id}")
async def get_task_status(task_id: str, request: Request):
    """Get task status from fastworker result cache."""
    fw = request.app.state.fw
    result = await fw.get_task_result(task_id)
    return result


@router.get("/{task_id}/stream")
async def stream_task_status(task_id: str):
    """Stream task status updates using NNG pub/sub."""

    async def event_generator():
        try:
            async for message in redis_pubsub.subscribe(f"agent:{task_id}"):
                if message.get("type") == "complete":
                    yield f"data: {json.dumps(message)}\n\n"
                    break
                else:
                    yield f"data: {json.dumps(message)}\n\n"
        except Exception as e:
            logger.error(f"Error in event generator: {e}")
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        },
    )
