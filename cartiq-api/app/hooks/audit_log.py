"""Audit logging hook for tool calls and agent activity."""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

from claude_agent_sdk import PostToolUseHookInput

logger = logging.getLogger(__name__)

AUDIT_LOG_DIR = Path(__file__).parent.parent.parent / "logs" / "audit"


async def audit_log_hook(input: PostToolUseHookInput) -> None:
    entry = {
        "session_id": input.session_id,
        "tool_name": input.tool_name,
        "tool_input": input.tool_input,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    try:
        AUDIT_LOG_DIR.mkdir(parents=True, exist_ok=True)
        log_file = AUDIT_LOG_DIR / f"{input.session_id}.jsonl"
        with open(log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception:
        logger.warning("Failed to write audit log", exc_info=True)
