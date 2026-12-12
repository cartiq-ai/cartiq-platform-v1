from logging.config import fileConfig
from sqlalchemy import engine_from_config
from sqlalchemy import pool
from alembic import context
import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.dirname(__file__)))

load_dotenv()

from cartiq_core.models.base import Base
from cartiq_core.models.user import User, UserSettings, UserClick, UserSavedItem, UserPersonalisation, UserNotification
from cartiq_core.models.search import Search, FeaturedSearch
from cartiq_core.models.product import Product, ProductCategory
from cartiq_core.models.category import Category, Tag
from cartiq_core.models.partner import Partner, PartnerCategory
from cartiq_core.models.recommendation import Recommendation
from cartiq_core.models.seo import SEOdetails
from cartiq_core.models.api_token import ApiToken

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./test.db")

config = context.config

if DATABASE_URL:
    config.set_main_option("sqlalchemy.url", DATABASE_URL)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata

def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    configuration = config.get_section(config.config_ini_section, {})

    url = configuration.get("sqlalchemy.url")
    if url and "aiosqlite" in url:
        url = url.replace("sqlite+aiosqlite://", "sqlite://")
        configuration["sqlalchemy.url"] = url

    if url and "postgresql" in url:
        url = url.replace("postgresql+asyncpg://", "postgresql://")
        configuration["sqlalchemy.url"] = url

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
