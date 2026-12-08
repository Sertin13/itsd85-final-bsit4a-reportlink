import os

import pytest
from sqlalchemy import create_engine, text

from app.config import Settings
from app.database import Database
from app.models import Base
from tests.database_guard import (
    DatabaseIdentity,
    UnsafeTestDatabaseError,
    validate_database_identity,
    validate_test_database_configuration,
    validate_test_database_url,
)

_VERIFIED_TEST_URL: str | None = None
_TEST_DATABASE_VERIFICATION_FAILED = False


def _verify_database_identity(engine) -> None:
    try:
        with engine.connect() as connection:
            row = (
                connection.execute(
                    text(
                        """
                        SELECT current_database() AS database_name,
                               current_user AS role_name,
                               current_setting('reportlink.disposable_test_db', true)
                                   AS disposable_marker,
                               pg_get_userbyid(database.datdba) = current_user
                                   AS is_database_owner,
                               role.rolsuper AS is_superuser,
                               role.rolcreaterole AS can_create_roles,
                               role.rolcreatedb AS can_create_databases,
                               role.rolreplication AS can_replicate,
                               database.datistemplate AS is_template
                        FROM pg_roles AS role
                        JOIN pg_database AS database
                          ON database.datname = current_database()
                        WHERE role.rolname = current_user
                        """
                    )
                )
                .mappings()
                .one_or_none()
            )
        if row is None:
            raise UnsafeTestDatabaseError("database identity is unavailable")
        validate_database_identity(DatabaseIdentity(**row))
    except UnsafeTestDatabaseError:
        raise
    except Exception as exc:
        raise UnsafeTestDatabaseError("disposable database identity check failed") from exc


def _verify_test_database_url(configured: str) -> None:
    engine = create_engine(
        configured,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    try:
        _verify_database_identity(engine)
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
        _verify_database_identity(engine)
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
