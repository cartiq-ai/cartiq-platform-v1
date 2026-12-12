from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi import Path
from fastapi.responses import RedirectResponse
from cartiq_core.database import get_db
from models import Search, Category, Product, Recommendation, User, Partner
from typing import Type, TypeVar, Dict

router = APIRouter(prefix="", tags=["seo"])
templates = Jinja2Templates(directory="templates")

# Type variable for BaseModel subclasses
T = TypeVar('T')

# Mapping of route prefixes to models and their template names
ROUTE_MAPPINGS: Dict[str, tuple[Type[T], str]] = {
    's': (Search, 'search.html'),
    'c': (Category, 'category.html'),
    'p': (Product, 'product.html'),
    'r': (Recommendation, 'recommendation.html'),
    'u': (User, 'user.html'),
    'a': (Partner, 'partner.html')
}

@router.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request,
            "user": request.state.user
        }
    )

@router.get("/{slug}/{prefix}/{virtual_id}")
async def generic_entity_handler(
    request: Request,
    db: AsyncSession = Depends(get_db),
    slug: str = Path(..., description="The slug of the entity"),
    prefix: str = Path(..., description="The route prefix (s/c/p/r/u/a)"),
    virtual_id: str = Path(..., description="The virtual ID of the entity")
):
    # Get the model and template name from the mapping
    if prefix not in ROUTE_MAPPINGS:
        return {"error": "Invalid route prefix"}, 404
        
    model_class, template_name = ROUTE_MAPPINGS[prefix]
    
    # Check if the entity exists
    entity = await db.execute(select(model_class).where(model_class.virtual_id == virtual_id))
    entity = entity.scalar_one_or_none()
    if not entity:
        return {"error": f"{model_class.__name__} not found"}, 404
        
    # Check if the slug is the same as the entity slug, else redirect to the correct slug
    if entity.slug != slug:
        return RedirectResponse(url=f"/{entity.slug}/{prefix}/{virtual_id}")
        
    # Return the template response with the appropriate context
    context = {
        "request": request,
        f"{model_class.__name__.lower()}_id": virtual_id
    }
    return templates.TemplateResponse(template_name, context) 
