"""Database module."""

import logging
from pathlib import Path
from threading import Lock

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models import room  # noqa: F401
from app.settings import get_settings

logger = logging.getLogger(__name__)

DB_DIR = Path(__file__).resolve().parents[1] / "db"
DB_URL = f"sqlite+aiosqlite:///{DB_DIR / 'app.db'}"
INIT_SQL = DB_DIR / "init.sql"


_engine: AsyncEngine | None = None
_engine_lock = Lock()


def get_engine() -> AsyncEngine:
    global _engine
    with _engine_lock:
        if _engine is None:
            settings = get_settings()
            database_url = settings.secrets.database_url
            if database_url is not None:
                logger.info("Using database URL from env settings.")
            else:
                logger.info("Using database URL from default settings.")
            _engine = create_async_engine(
                url=database_url.get_secret_value()
                if database_url is not None
                else DB_URL,
                echo=settings.config.database_echo,
            )
        return _engine


async def get_session():
    async with AsyncSession(bind=get_engine()) as session:
        yield session


async def init_db():
    async with get_engine().begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
        await connection.exec_driver_sql(INIT_SQL.read_text(encoding="utf-8"))
