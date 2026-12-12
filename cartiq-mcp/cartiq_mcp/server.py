import logging
import os

from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

from .middleware.auth import verify_token
from .tools import public, admin

load_dotenv()

logger = logging.getLogger(__name__)

MCP_HOST = os.getenv("MCP_HOST", "0.0.0.0")
MCP_PORT = int(os.getenv("MCP_PORT", "8002"))


class MCPAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        if path in ("/health", "/sse", "/mcp/sse", "/mcp/messages/"):
            return await call_next(request)

        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return JSONResponse(
                {"error": "Missing or invalid Authorization header"},
                status_code=401,
            )

        token = auth_header[7:]
        auth_context = await verify_token(token)
        if not auth_context:
            return JSONResponse(
                {"error": "Invalid or expired token"},
                status_code=401,
            )

        request.state.auth_context = auth_context
        request.state.scope = auth_context["scope"]
        return await call_next(request)


def create_server() -> FastMCP:
    server = FastMCP(
        name="CartIQ",
        instructions="CartIQ MCP server for e-commerce search, product discovery, and crawler management.",
        host=MCP_HOST,
        port=MCP_PORT,
        sse_path="/mcp/sse",
        message_path="/mcp/messages/",
    )

    server.add_tool(
        public.search_products,
        name="search_products",
        description="Search for products across all e-commerce partners. Supports text search, price range, category, brand, and rating filters.",
    )
    server.add_tool(
        public.get_product,
        name="get_product",
        description="Get detailed information about a specific product by its ID.",
    )
    server.add_tool(
        public.get_product_by_slug,
        name="get_product_by_slug",
        description="Get detailed information about a product by its URL slug.",
    )
    server.add_tool(
        public.list_categories,
        name="list_categories",
        description="List all product categories available in CartIQ.",
    )
    server.add_tool(
        public.get_category,
        name="get_category",
        description="Get a category with its products by slug.",
    )
    server.add_tool(
        public.get_recommendations,
        name="get_recommendations",
        description="Get top-rated product recommendations, optionally filtered by category.",
    )

    server.add_tool(
        admin.manage_domain,
        name="manage_domain",
        description="Manage a crawler domain. Action: enable, disable, toggle, or status.",
    )
    server.add_tool(
        admin.get_crawl_status,
        name="get_crawl_status",
        description="Get crawler status. Optionally filter by domain.",
    )
    server.add_tool(
        admin.generate_seo_landing,
        name="generate_seo_landing",
        description="Generate an SEO-optimized buying guide landing page.",
    )
    server.add_tool(
        admin.generate_sitemap,
        name="generate_sitemap",
        description="Return all public dynamic URLs for sitemap generation.",
    )

    return server


def main():
    import uvicorn

    server = create_server()

    @server.custom_route("/health", methods=["GET"])
    async def health(request):
        return JSONResponse({"status": "ok", "service": "cartiq-mcp"})

    app = server.sse_app()
    app.add_middleware(MCPAuthMiddleware)

    logger.info("CartIQ MCP server starting on http://%s:%s", MCP_HOST, MCP_PORT)
    uvicorn.run(app, host=MCP_HOST, port=MCP_PORT)


if __name__ == "__main__":
    main()
