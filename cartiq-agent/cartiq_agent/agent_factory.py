import logging
import os

from claude_agent_sdk import ClaudeAgentOptions
from claude_agent_sdk.types import McpSSEServerConfig

logger = logging.getLogger(__name__)

OLLAMA_API_KEY = __import__("os").getenv("OLLAMA_API_KEY", "")
ANTHROPIC_BASE_URL = __import__("os").getenv("ANTHROPIC_BASE_URL", "https://ollama.com/api")


def _ollama_mcp_server():
    from .ollama_mcp.ollama_server import create_ollama_mcp_server

    return create_ollama_mcp_server()


def _cartiq_mcp_server() -> dict:
    mcp_url = __import__("os").getenv("MCP_URL", "http://localhost:8002/mcp/sse")
    mcp_token = __import__("os").getenv("MCP_TOKEN", "")

    config = McpSSEServerConfig(
        url=mcp_url,
    )
    if mcp_token:
        config["headers"] = {"Authorization": f"Bearer {mcp_token}"}
    return config


def _base_options(
    session_id: str | None = None,
    system_prompt: str = "",
    skills_dir: str = "",
) -> ClaudeAgentOptions:
    return ClaudeAgentOptions(
        model="qwen-3.5:27b",
        permission_mode="acceptEdits",
        skills=[skills_dir] if skills_dir else [],
        mcp_servers={
            "ollama": _ollama_mcp_server(),
            "cartiq": _cartiq_mcp_server(),
        },
        session_id=session_id,
        session_store=_get_session_store() if session_id else None,
        system_prompt=system_prompt,
        max_turns=30,
        cwd=os.getcwd(),
        env={
            "ANTHROPIC_BASE_URL": ANTHROPIC_BASE_URL,
            "ANTHROPIC_API_KEY": OLLAMA_API_KEY,
            "OLLAMA_API_KEY": OLLAMA_API_KEY,
        },
    )


def _get_session_store():
    from .session_store import get_session_store

    return get_session_store()


def create_shopping_agent(session_id: str | None = None, skills_dir: str = "") -> ClaudeAgentOptions:
    system_prompt = """You are a shopping assistant for the CartIQ e-commerce search platform.

Your job is to help users find products they want to buy. When a user asks about a product:

1. Extract their preferences from the query (budget, features, brand, category, etc.)
2. Use cartiq.search_products to search the platform's product database
3. Use cartiq.get_recommendations to find top-rated alternatives
4. Use ollama_web_search if you need broader web results beyond the platform's catalog
5. Use ollama_web_fetch to get details from external product pages
6. Synthesize findings into a ranked list of recommendations
7. For each recommendation, include: product name, price, key features, and why it matches

Always publish progress updates as you work through these steps. Be conversational and helpful."""
    return _base_options(session_id=session_id, system_prompt=system_prompt, skills_dir=skills_dir)


def create_crawler_config_agent(session_id: str | None = None, skills_dir: str = "") -> ClaudeAgentOptions:
    system_prompt = """You are a crawler configuration agent for the CartIQ platform.

Your job is to analyze an e-commerce website and generate a complete crawler configuration file. Given a domain:

1. Fetch the homepage and key pages using WebFetch
2. Identify the URL patterns for product pages, category pages, and pagination
3. Find sitemaps (check /sitemap.xml, /robots.txt, etc.)
4. Detect whether JavaScript rendering is needed (SPA, dynamic content)
5. Identify CSS selectors for: product name, price, description, images, SKU, availability
6. Use cartiq.manage_domain to register and enable the domain after configuration
7. Write a complete domain configuration JSON file to fixtures/domains/{domain}.json

The output JSON must follow this schema:
{
  "domain": "example.com",
  "product_url_patterns": ["/product/*", "/p/*"],
  "category_url_patterns": ["/category/*", "/collections/*"],
  "pagination_pattern": "?page={page}",
  "requires_javascript": false,
  "selectors": {
    "product_name": "h1.product-title",
    "price": ".price-current",
    "description": ".product-description",
    "images": ".product-image img",
    "sku": ".product-sku",
    "availability": ".stock-status"
  },
  "sitemap_urls": ["https://example.com/sitemap.xml"]
}

Be thorough and precise. The quality of the crawler config directly impacts the quality of product data extraction."""
    return _base_options(session_id=session_id, system_prompt=system_prompt, skills_dir=skills_dir)
