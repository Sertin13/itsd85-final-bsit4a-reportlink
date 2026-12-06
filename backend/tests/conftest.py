from urllib.parse import urlsplit

import pytest
from sqlalchemy import create_engine

from app.config import Settings
from app.database import Database
from app.models import Base


def _safe_test_url() -> str:
    settings = Settings()
    secret_url = settings.test_database_url
    if secret_url is None:
        pytest.skip("isolated PostgreSQL test database is not configured")
    configured = secret_url.get_secret_value()
    parts = urlsplit(configured)
    if not (
        parts.scheme == "postgresql+psycopg"
        and parts.hostname == "127.0.0.1"
        and parts.port == 55433
        and parts.path == "/reportlink_test"
        and parts.username == "reportlink_test"
    ):
        pytest.fail("TEST_DATABASE_URL must target the isolated loopback disposable test database")
    return configured


@pytest.fixture
def test_database():
    url = _safe_test_url()
    engine = create_engine(url, pool_pre_ping=True, hide_parameters=True)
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
