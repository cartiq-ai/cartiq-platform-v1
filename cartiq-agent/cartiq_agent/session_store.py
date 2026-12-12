import json
import logging
import os
from pathlib import Path

from claude_agent_sdk import SessionStore

logger = logging.getLogger(__name__)


class JsonlSessionStore(SessionStore):
    def __init__(self, sessions_dir: str):
        self.sessions_dir = Path(sessions_dir)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)

    def _session_path(self, session_id: str) -> Path:
        safe_id = session_id.replace("/", "_").replace("..", "_")
        return self.sessions_dir / f"{safe_id}.jsonl"

    def load(self, session_id: str) -> list[dict]:
        path = self._session_path(session_id)
        if not path.exists():
            return []
        messages = []
        with open(path) as f:
            for line in f:
                line = line.strip()
                if line:
                    messages.append(json.loads(line))
        return messages

    def append(self, session_id: str, message: dict) -> None:
        path = self._session_path(session_id)
        with open(path, "a") as f:
            f.write(json.dumps(message) + "\n")

    def delete(self, session_id: str) -> None:
        path = self._session_path(session_id)
        if path.exists():
            path.unlink()

    def list_sessions(self) -> list[str]:
        sessions = []
        for f in sorted(
            self.sessions_dir.glob("*.jsonl"),
            key=os.path.getmtime,
            reverse=True,
        ):
            sessions.append(f.stem)
        return sessions

    def list_subkeys(self, session_id: str) -> list[str]:
        return []

    def list_session_summaries(self) -> list[dict]:
        summaries = []
        for session_id in self.list_sessions():
            messages = self.load(session_id)
            preview = ""
            if messages:
                first = messages[0]
                if isinstance(first, dict):
                    content = first.get("content", "")
                    if isinstance(content, list):
                        for block in content:
                            if isinstance(block, dict) and block.get("type") == "text":
                                preview = block.get("text", "")[:100]
                                break
                    elif isinstance(content, str):
                        preview = content[:100]
            summaries.append({"session_id": session_id, "preview": preview})
        return summaries


def get_session_store() -> JsonlSessionStore:
    sessions_dir = os.getenv(
        "AGENT_SESSIONS_DIR",
        os.path.join(os.path.dirname(__file__), "..", "..", ".sessions"),
    )
    return JsonlSessionStore(sessions_dir)
