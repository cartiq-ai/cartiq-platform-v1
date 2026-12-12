from fastapi import APIRouter
from .auth import router as auth_router
from .search import router as search_router
from .users import router as users_router
from .products import router as products_router
from .events import router as events_router
from .sitemap import router as sitemap_router
from .categories import router as categories_router

from .landings import router as landings_router
from .mcp_tokens import router as mcp_tokens_router
from .mcp_config import router as mcp_config_router

# V1 API Router
v1_router = APIRouter(prefix="/v1", tags=["v1"])

# Include all v1 routers
v1_router.include_router(auth_router)
v1_router.include_router(search_router)
v1_router.include_router(users_router)
v1_router.include_router(products_router)
v1_router.include_router(events_router)
v1_router.include_router(sitemap_router)
v1_router.include_router(categories_router)
v1_router.include_router(landings_router)
v1_router.include_router(mcp_tokens_router)
v1_router.include_router(mcp_config_router)
