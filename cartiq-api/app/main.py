from fastapi import FastAPI, Request, Response
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import logging

from routers import search, task, recommendations, auth, user, seo, config
from routers import agent_search, agent_crawler, agent_stream
from routers.v1 import v1_router
from cartiq_core.models.user import AnonymousUser
from datetime import datetime
import uuid
import json
import sentry_sdk
import os
from middlewares.user_session import UserMiddleware
from services.lifecycle import lifespan_handler

app = FastAPI(lifespan=lifespan_handler)
templates = Jinja2Templates(directory="templates")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

logger = logging.getLogger(__name__)

# Add middleware
app.add_middleware(UserMiddleware)

# Include routers
app.include_router(auth.auth_router)
app.include_router(search.router)
app.include_router(task.router)
app.include_router(recommendations.router)
app.include_router(user.router)
app.include_router(seo.router)
app.include_router(config.router)

# Include agent routers
app.include_router(agent_search.router)
app.include_router(agent_crawler.router)
app.include_router(agent_stream.router)

# Include V1 API router
app.include_router(v1_router)

sentry_sdk.init(
    dsn=os.getenv("GLITCHTIP_DSN"),
    environment=os.getenv("DEPLOYMENT_ENV"),
    traces_sample_rate=float(os.getenv("GLITCHTIP_TRACES_SAMPLE_RATE", 1.0)),
    profiles_sample_rate=float(os.getenv("GLITCHTIP_PROFILES_SAMPLE_RATE", 1.0)),
)