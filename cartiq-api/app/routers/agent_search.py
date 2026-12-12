import logging
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter(prefix="/agent", tags=["agent"])
logger = logging.getLogger(__name__)


class SearchRequest(BaseModel):
    query: str
    session_id: str | None = None


class AgentResponse(BaseModel):
    session_id: str
    status: str = "started"
    stream_url: str


@router.post("/search", response_model=AgentResponse)
async def start_search(req: SearchRequest, request: Request) -> AgentResponse:
    session_id = req.session_id or str(uuid.uuid4())

    fw = request.app.state.fw
    await fw.delay("agent_search", session_id, req.query)

    return AgentResponse(
        session_id=session_id,
        stream_url=f"/agent/{session_id}/stream",
    )
