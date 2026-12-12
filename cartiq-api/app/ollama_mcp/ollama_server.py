import json
import logging
from dataclasses import dataclass
from typing import Any

import httpx
from claude_agent_sdk import SdkMcpTool, create_sdk_mcp_server

from config import OLLAMA_API_KEY, OLLAMA_BASE_URL

logger = logging.getLogger(__name__)

WEB_SEARCH_URL = f"{OLLAMA_BASE_URL}/web_search"
WEB_FETCH_URL = f"{OLLAMA_BASE_URL}/web_fetch"


@dataclass
class WebSearchInput:
    query: str
    max_results: int = 10


@dataclass
class WebFetchInput:
    url: str


async def _ollama_web_search(input: WebSearchInput) -> dict[str, Any]:
    """Search the web via Ollama Cloud."""
    headers = {
        "Authorization": f"Bearer {OLLAMA_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"query": input.query, "max_results": input.max_results}

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(WEB_SEARCH_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    logger.info("ollama_web_search: query=%s results=%d", input.query, len(data.get("results", [])))
    return data


async def _ollama_web_fetch(input: WebFetchInput) -> dict[str, Any]:
    """Fetch and extract content from a URL via Ollama Cloud."""
    headers = {
        "Authorization": f"Bearer {OLLAMA_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {"url": input.url}

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(WEB_FETCH_URL, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

    logger.info("ollama_web_fetch: url=%s ok=%s", input.url, data.get("title", "no title"))
    return data


def create_ollama_mcp_server():
    return create_sdk_mcp_server(
        name="ollama",
        version="1.0.0",
        tools=[
            SdkMcpTool(
                name="ollama_web_search",
                description="Search the web for current information. Returns search results with titles, URLs, and snippets.",
                input_schema=WebSearchInput,
                handler=_ollama_web_search,
            ),
            SdkMcpTool(
                name="ollama_web_fetch",
                description="Fetch and extract clean content from a web page. Returns the page title, main content, and links.",
                input_schema=WebFetchInput,
                handler=_ollama_web_fetch,
            ),
        ],
    )
