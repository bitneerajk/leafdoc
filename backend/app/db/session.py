from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool
from app.config import settings
from app.db.models import Base
import logging

logger = logging.getLogger(__name__)

def normalize_database_url(url: str) -> str:
    """Accept URLs as given by Neon/Render/Supabase and make them asyncpg-ready.

    postgres://... or postgresql://...  ->  postgresql+asyncpg://...
    sslmode=require                     ->  ssl=require   (asyncpg's spelling)
    channel_binding=...                 ->  dropped (not supported by asyncpg)
    """
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+asyncpg://" + url[len("postgresql://"):]
    if not url.startswith("postgresql+asyncpg://"):
        return url
    parts = urlsplit(url)
    q = []
    for k, v in parse_qsl(parts.query, keep_blank_values=True):
        if k == "channel_binding":
            continue
        if k == "sslmode":
            k = "ssl"
        q.append((k, v))
    return urlunsplit(parts._replace(query=urlencode(q)))


engine = create_async_engine(normalize_database_url(settings.DATABASE_URL), echo=settings.DEBUG, poolclass=NullPool)

AsyncSessionLocal = async_sessionmaker(
    bind=engine, class_=AsyncSession,
    expire_on_commit=False, autocommit=False, autoflush=False,
)


async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Database tables created")
