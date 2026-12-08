import os

import pytest
from sqlalchemy import create_engine

from app.config import Settings
from app.database import Database
from app.models import Base
from tests.database_guard import (
    UnsafeTestDatabaseError,
    validate_test_database_configuration,
    validate_test_database_url,
    verify_database_identity,
)

_VERIFIED_TEST_URL: str | None = None
_TEST_DATABASE_VERIFICATION_FAILED = False


def _verify_test_database_url(configured: str) -> None:
    engine = create_engine(
        configured,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    try:
        verify_database_identity(engine)
    finally:
        engine.dispose()


def pytest_sessionstart(session) -> None:
    """Redirect default app configuration only after verifying the test DB."""
    global _VERIFIED_TEST_URL, _TEST_DATABASE_VERIFICATION_FAILED
    try:
        settings = Settings()
        test_url = (
            settings.test_database_url.get_secret_value()
            if settings.test_database_url is not None
            else None
        )
        default_url = (
            settings.database_url.get_secret_value() if settings.database_url is not None else None
        )
        safe_url = validate_test_database_configuration(test_url, default_url)
        _verify_test_database_url(safe_url)
        _VERIFIED_TEST_URL = safe_url
    except Exception:
        _TEST_DATABASE_VERIFICATION_FAILED = True
        os.environ["DATABASE_URL"] = (
            "postgresql+psycopg://blocked:blocked@127.0.0.1:1/reportlink_test"
        )


def _safe_test_url() -> str:
    if _TEST_DATABASE_VERIFICATION_FAILED or _VERIFIED_TEST_URL is None:
        pytest.fail(
            "database integration tests require an independently verified disposable PostgreSQL database",
            pytrace=False,
        )
    settings = Settings()
    secret_url = settings.test_database_url
    configured = secret_url.get_secret_value() if secret_url is not None else None
    try:
        configured = validate_test_database_url(configured)
    except UnsafeTestDatabaseError:
        pytest.fail(
            "database integration tests require a valid disposable TEST_DATABASE_URL",
            pytrace=False,
        )
    if configured != _VERIFIED_TEST_URL:
        pytest.fail(
            "TEST_DATABASE_URL changed after disposable database verification",
            pytrace=False,
        )
    return configured


@pytest.fixture
def test_database():
    url = _safe_test_url()
    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
    try:
        verify_database_identity(engine)
    except UnsafeTestDatabaseError:
        engine.dispose()
        pytest.fail(
            "database integration tests require an independently verified disposable PostgreSQL database",
            pytrace=False,
        )

    try:
        Base.metadata.drop_all(engine)
        with engine.begin() as connection:
            connection.exec_driver_sql("DROP TABLE IF EXISTS alembic_version")
        Base.metadata.create_all(engine)
        database = Database(Settings(_env_file=None, database_url=url))
        yield database, engine
    finally:
        Base.metadata.drop_all(engine)
        with engine.begin() as connection:
            connection.exec_driver_sql("DROP TABLE IF EXISTS alembic_version")
        engine.dispose()
