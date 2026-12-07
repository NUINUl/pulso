"""PostgreSQL connection and per-request session."""
from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from core.config import settings

# pool_pre_ping checks the connection is still alive before using it
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """Base class for all models."""


def get_db() -> Iterator[Session]:
    """FastAPI dependency: opens a session and closes it when the request ends."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
