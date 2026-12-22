"""Database module."""

from pathlib import Path
from threading import Lock

from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models import rooms_model  # noqa: F401

DB_DIR = Path(__file__).resolve().parents[1] / "db"
DB_URL = f"sqlite+aiosqlite:///{DB_DIR / 'app.db'}"
INIT_SQL = DB_DIR / "init.sql"


_engine: AsyncEngine | None = None
_engine_lock = Lock()


def get_engine() -> AsyncEngine:
    global _engine
    with _engine_lock:
        if _engine is None:
            _engine = create_async_engine(url=DB_URL, echo=True)
        return _engine


async def get_session():
    async with AsyncSession(bind=get_engine()) as session:
        yield session


async def init_db():
    async with get_engine().begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)
        await connection.exec_driver_sql(INIT_SQL.read_text(encoding="utf-8"))
