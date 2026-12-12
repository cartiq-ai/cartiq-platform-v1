"""MCP connect config endpoint — returns platform-specific config snippets."""

import os

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from cartiq_core.database import get_db
from cartiq_core.models.user import User
from cartiq_core.models.api_token import ApiToken
from .auth import get_current_user

router = APIRouter(prefix="/users/mcp-config", tags=["mcp-config"])

MCP_BASE_URL = os.getenv("MCP_BASE_URL", "https://cartiq.ai")
MCP_SSE_PATH = "/mcp/sse"

PLATFORMS = {
    "claude_desktop": {
        "name": "Claude Desktop",
        "icon": "claude",
        "install_steps": [
            "Open Claude Desktop Settings",
            "Go to Developer > MCP Servers",
            "Add the config below",
        ],
        "config": {
            "mcpServers": {
                "cartiq": {
                    "type": "sse",
                    "url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
                    "headers": {"Authorization": "Bearer <TOKEN>"},
                }
            }
        },
    },
    "cursor": {
        "name": "Cursor IDE",
        "icon": "cursor",
        "install_steps": [
            "Open Cursor Settings (Cmd+Shift+P > Cursor Settings)",
            "Go to the MCP tab",
            "Add a new MCP server with the config below",
        ],
        "config": {
            "mcpServers": {
                "cartiq": {
                    "type": "sse",
                    "url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
                    "headers": {"Authorization": "Bearer <TOKEN>"},
                }
            }
        },
    },
    "continue_dev": {
        "name": "Continue.dev (VS Code)",
        "icon": "continue",
        "install_steps": [
            "Open VS Code",
            "Edit ~/.continue/config.json",
            "Add the config below under experimental.modelContextProtocolServers",
        ],
        "config": {
            "experimental": {
                "modelContextProtocolServers": [
                    {
                        "transport": {
                            "type": "sse",
                            "url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
                            "headers": {
                                "Authorization": "Bearer <TOKEN>"
                            },
                        }
                    }
                ]
            }
        },
    },
    "open_webui": {
        "name": "Open WebUI",
        "icon": "openwebui",
        "install_steps": [
            "Open Open WebUI Settings",
            "Go to MCP Servers section",
            "Add a new server with the config below",
        ],
        "config": {
            "mcp_servers": {
                "cartiq": {
                    "url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
                    "headers": {"Authorization": "Bearer <TOKEN>"},
                }
            }
        },
    },
    "windsurf": {
        "name": "Windsurf",
        "icon": "windsurf",
        "install_steps": [
            "Open Windsurf Settings",
            "Navigate to MCP Servers",
            "Add the config below",
        ],
        "config": {
            "mcpServers": {
                "cartiq": {
                    "type": "sse",
                    "url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
                    "headers": {"Authorization": "Bearer <TOKEN>"},
                }
            }
        },
    },
    "chatgpt": {
        "name": "ChatGPT (Custom GPT)",
        "icon": "chatgpt",
        "install_steps": [
            "Open ChatGPT and go to 'Explore GPTs'",
            "Click 'Create' to make a Custom GPT",
            "Add an Action with the OpenAPI schema URL below",
            "Use the token as Bearer auth in the Action headers",
        ],
        "note": "ChatGPT doesn't natively support MCP yet. Use Custom GPT Actions with the OpenAPI schema as a fallback.",
        "config": {
            "openapi": f"{MCP_BASE_URL}/openapi.json",
            "auth": "Bearer <TOKEN>",
        },
    },
}

TOOLS_LIST = [
    {"name": "search_products", "description": "Search across e-commerce products with filters", "scope": "public"},
    {"name": "get_product", "description": "Get product details by database ID", "scope": "public"},
    {"name": "get_product_by_slug", "description": "Get product by URL-friendly slug", "scope": "public"},
    {"name": "list_categories", "description": "List all product categories", "scope": "public"},
    {"name": "get_category", "description": "Get a category with its top products", "scope": "public"},
    {"name": "get_recommendations", "description": "Get top-rated product recommendations", "scope": "public"},
    {"name": "manage_domain", "description": "Manage crawler domain settings", "scope": "admin"},
    {"name": "get_crawl_status", "description": "View crawler status and logs", "scope": "admin"},
    {"name": "generate_seo_landing", "description": "Generate AI-powered SEO landing pages", "scope": "admin"},
    {"name": "generate_sitemap", "description": "Generate all dynamic sitemap URLs", "scope": "admin"},
]


@router.get("")
async def get_mcp_config(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return MCP server config with platform-specific snippets."""
    result = await db.execute(
        select(ApiToken).where(
            ApiToken.user_id == current_user.id,
            ApiToken.is_active == True,
        ).order_by(ApiToken.created_at.desc())
    )
    tokens = result.scalars().all()

    return {
        "mcp_url": f"{MCP_BASE_URL}{MCP_SSE_PATH}",
        "mcp_server_name": "cartiq",
        "tokens": [
            {
                "id": t.id,
                "name": t.name,
                "prefix": t.prefix,
                "scope": t.scope.value,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "last_used_at": t.last_used_at.isoformat() if t.last_used_at else None,
            }
            for t in tokens
        ],
        "platforms": PLATFORMS,
        "documentation_url": "/docs/mcp",
        "tools_list": TOOLS_LIST,
    }
