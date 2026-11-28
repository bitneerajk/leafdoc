"""
LeafDoc – Alembic Migration Environment
Supports async SQLAlchemy with PostgreSQL.
"""

import asyncio
from logging.config import fileConfig
from sqlalchemy     import pool
from sqlalchemy.engine         import Connection
from sqlalchemy.ext.asyncio    import async_engine_from_config
from alembic import context

# Import all models so Alembic can detect them
from app.db.models import Base
from app.config    import settings

# Alembic Config object
config = context.config

# Set DB URL from app settings
config.set_main_option("sqlalchemy.url", settings.DATABASE_URL.replace(
    "postgresql+asyncpg", "postgresql+psycopg2"
))

# Logging setup
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Metadata for autogenerate
target_metadata = Base.metadata


# ── Offline migrations (no live DB needed) ────────────────────────────────────
def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url              = url,
        target_metadata  = target_metadata,
        literal_binds    = True,
        dialect_opts     = {"paramstyle": "named"},
        compare_type     = True,
    )
    with context.begin_transaction():
        context.run_migrations()


# ── Online migrations (with live DB connection) ───────────────────────────────
def do_run_migrations(connection: Connection) -> None:
    context.configure(
        connection      = connection,
        target_metadata = target_metadata,
        compare_type    = True,
    )
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix      = "sqlalchemy.",
        poolclass   = pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


# ── Entry point ───────────────────────────────────────────────────────────────
if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
