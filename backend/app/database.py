"""Database engine, session factory and the declarative base for models."""
from collections.abc import Iterator

from fastapi import Request
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Base class for all ORM models."""


def build_engine(database_url: str) -> Engine:
    """Create an engine; SQLite gets foreign keys switched on.

    Server databases pre-ping pooled connections, because hosted Postgres
    (Neon, for one) suspends when idle and drops connections the pool still holds.
    """
    is_sqlite = database_url.startswith("sqlite")
    if is_sqlite:
        engine = create_engine(database_url, connect_args={"check_same_thread": False})
    else:
        engine = create_engine(database_url, pool_pre_ping=True)

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _enable_sqlite_foreign_keys(dbapi_connection, _record):
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.close()

    return engine


def build_session_factory(engine: Engine) -> sessionmaker[Session]:
    return sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


def get_db(request: Request) -> Iterator[Session]:
    """FastAPI dependency yielding a session bound to this app's database."""
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()
