"""Database connection used by the API.

Locally, with no DATABASE_URL, the app stores rows in SQLite under data/app.db.
On Appliku, appliku.yml injects DATABASE_URL from the attached PostgreSQL database.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


class Base(DeclarativeBase):
    pass


def database_url() -> str:
    raw = os.environ.get("DATABASE_PRIVATE_URL") or os.environ.get("DATABASE_URL")
    if not raw:
        data_dir = ROOT / "data"
        data_dir.mkdir(parents=True, exist_ok=True)
        return f"sqlite:///{(data_dir / 'app.db').as_posix()}"
    if raw.startswith("postgres://"):
        raw = "postgresql://" + raw[len("postgres://") :]
    if raw.startswith("postgresql://") and not raw.startswith("postgresql+"):
        raw = "postgresql+psycopg://" + raw[len("postgresql://") :]
    return raw


def engine_name(url: str) -> str:
    if url.startswith("sqlite"):
        return "sqlite"
    if url.startswith("postgresql"):
        return "postgresql"
    return url.split(":", 1)[0]


URL = database_url()
ENGINE_NAME = engine_name(URL)

connect_args = {"check_same_thread": False} if URL.startswith("sqlite") else {}
engine = create_engine(URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
