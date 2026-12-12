import logging
import uuid

from fastapi import APIRouter, Request
from pydantic import BaseModel

router = APIRouter(prefix="/agent", tags=["agent"])
logger = logging.getLogger(__name__)


class CrawlerConfigRequest(BaseModel):
    domain: str
    session_id: str | None = None


class CrawlerConfigResponse(BaseModel):
    session_id: str
    status: str = "started"
    stream_url: str
    output_file: str


@router.post("/crawler-config", response_model=CrawlerConfigResponse)
async def start_crawler_config(req: CrawlerConfigRequest, request: Request) -> CrawlerConfigResponse:
    session_id = req.session_id or str(uuid.uuid4())
    domain = req.domain.strip().lower().rstrip("/")

    fw = request.app.state.fw
    await fw.delay("agent_crawler_config", session_id, domain)

    return CrawlerConfigResponse(
        session_id=session_id,
        stream_url=f"/agent/{session_id}/stream",
        output_file=f"fixtures/domains/{domain}.json",
    )
