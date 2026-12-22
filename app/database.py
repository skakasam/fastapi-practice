"""Database module."""

from pathlib import Path
from threading import Lock

from sqlalchemy.engine import Engine
from sqlmodel import Session, SQLModel, create_engine

from app.models import rooms_model  # noqa: F401

DB_DIR = Path(__file__).resolve().parents[1] / "db"

if not DB_DIR.exists():
    DB_DIR.mkdir(parents=True)

DB_URL: str = f"sqlite:///{DB_DIR / 'app.db'}"


_engine: Engine | None = None
_engine_lock = Lock()


def get_engine() -> Engine:
    global _engine
    with _engine_lock:
        if _engine is None:
            _engine = create_engine(
                DB_URL,
                echo=True,
                connect_args={"check_same_thread": False},
            )
        return _engine


def get_session():
    with Session(bind=get_engine()) as session:
        yield session


def init_db():
    SQLModel.metadata.create_all(bind=get_engine())

    init_sql_path = DB_DIR / "init.sql"
    with get_engine().begin() as connection:
        connection.exec_driver_sql(init_sql_path.read_text(encoding="utf-8"))
