from collections.abc import Iterator
from contextlib import contextmanager

from fastapi import Request
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings


def session_dependency(request: Request) -> Iterator[Session]:
    """FastAPI dependency that always closes the request-scoped session."""
    database: Database = request.app.state.database
    with database.session() as session:
        yield session


class DatabaseNotConfigured(RuntimeError):
    pass


class Database:
    """Lazy SQLAlchemy engine and transaction lifecycle for one configured database."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._engine: Engine | None = None
        self._sessions: sessionmaker[Session] | None = None

    @property
    def engine(self) -> Engine:
        if self._engine is None:
            if self._settings.database_url is None:
                raise DatabaseNotConfigured("Database is not configured")
            url = self._settings.database_url.get_secret_value()
            if not url.startswith("postgresql+psycopg://"):
                raise DatabaseNotConfigured("Database configuration is unsupported")
            try:
                self._engine = create_engine(
                    url,
                    pool_pre_ping=True,
                    hide_parameters=True,
                    echo=False,
                    connect_args={"connect_timeout": 2},
                )
            except (SQLAlchemyError, ValueError) as exc:
                raise DatabaseNotConfigured("Database configuration is invalid") from exc
            self._sessions = sessionmaker(self._engine, expire_on_commit=False)
        return self._engine

    @contextmanager
    def session(self) -> Iterator[Session]:
        self.engine
        assert self._sessions is not None
        session = self._sessions()
        try:
            yield session
        finally:
            session.close()

    @contextmanager
    def transaction(self) -> Iterator[Session]:
        with self.session() as session:
            with session.begin():
                yield session

    def check_ready(self) -> str:
        if self._settings.database_url is None:
            raise DatabaseNotConfigured("Database is not configured")
        try:
            with self.engine.connect() as connection:
                with connection.begin():
                    connection.execute(text("SET LOCAL statement_timeout = 2000"))
                    connection.execute(text("SELECT 1"))
        except (DatabaseNotConfigured, SQLAlchemyError, OSError):
            return "unavailable"
        return "connected"

    def dispose(self) -> None:
        if self._engine is not None:
            self._engine.dispose()
            self._engine = None
            self._sessions = None
