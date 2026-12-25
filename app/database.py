"""Database module."""

import logging
import sqlite3
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Lock

from sqlalchemy import event
from sqlalchemy.exc import OperationalError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

from app.exceptions import ExternalServiceError
from app.models import booking, room, user  # noqa: F401
from app.settings import get_settings

logger = logging.getLogger(__name__)

DB_DIR = Path(__file__).resolve().parents[1] / "db"
DB_URL = f"sqlite+aiosqlite:///{DB_DIR / 'app.db'}"
USERS_SEED_SQL = DB_DIR / "users_seed.sql"
ROOMS_SEED_SQL = DB_DIR / "rooms_seed.sql"
BOOKINGS_SEED_SQL = DB_DIR / "bookings_seed.sql"


_engine: AsyncEngine | None = None
_engine_lock = Lock()


def configure_sqlite_connection(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    try:
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA busy_timeout=5000")
    finally:
        cursor.close()


def get_engine() -> AsyncEngine:
    global _engine
    with _engine_lock:
        if _engine is None:
            settings = get_settings()
            database_url = settings.secrets.database_url
            engine_url = database_url.get_secret_value() if database_url is not None else DB_URL

            if database_url is not None:
                logger.info("Using database URL from env settings.")
            else:
                logger.info("Using database URL from default settings.")

            _engine = create_async_engine(
                url=engine_url,
                echo=settings.config.database_echo,
            )
            if _engine.dialect.name == "sqlite":
                event.listen(
                    _engine.sync_engine,
                    "connect",
                    configure_sqlite_connection,
                )
        return _engine


@asynccontextmanager
async def write_transaction(session: AsyncSession) -> AsyncGenerator[None]:
    try:
        async with session.begin():
            connection = await session.connection()
            if connection.dialect.name == "sqlite":
                await connection.exec_driver_sql("BEGIN IMMEDIATE")
            yield
    except OperationalError as exc:
        error_code = getattr(exc.orig, "sqlite_errorcode", None)
        if (
            isinstance(exc.orig, sqlite3.OperationalError)
            and isinstance(error_code, int)
            and error_code & 0xFF == sqlite3.SQLITE_BUSY
        ):
            logger.warning("SQLite is busy; write transaction could not complete")
            raise ExternalServiceError(
                service="SQLite DB",
                message="Database is busy. Please try again later.",
            ) from exc
        raise


async def get_session():
    async with AsyncSession(bind=get_engine()) as session:
        yield session


async def init_db():
    async with get_engine().begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)


async def seed_db():
    async with get_engine().begin() as connection:
        await connection.exec_driver_sql(USERS_SEED_SQL.read_text(encoding="utf-8"))
        await connection.exec_driver_sql(ROOMS_SEED_SQL.read_text(encoding="utf-8"))
        await connection.exec_driver_sql(BOOKINGS_SEED_SQL.read_text(encoding="utf-8"))
