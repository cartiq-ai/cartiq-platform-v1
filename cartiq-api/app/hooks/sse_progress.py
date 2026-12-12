"""PostToolUse hook that publishes progress events via NNG pub/sub for SSE streaming."""

import logging
from datetime import datetime, timezone

from claude_agent_sdk import PostToolUseHookInput

logger = logging.getLogger(__name__)


async def sse_progress_hook(input: PostToolUseHookInput) -> None:
    event = {
        "type": "agent_progress",
        "session_id": input.session_id,
        "tool_name": input.tool_name,
        "tool_input": input.tool_input,
        "tool_output": input.tool_output,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    logger.info("agent_progress: %s", event)

    try:
        from services.nng_pubsub_compatibility import nng_pubsub

        pubsub = nng_pubsub
        if pubsub:
            await pubsub.publish(f"agent:{input.session_id}", event)
    except Exception:
        logger.debug("NNG pub/sub not available for progress event", exc_info=True)
