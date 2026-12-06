from logging.config import fileConfig
from urllib.parse import urlsplit

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import Settings
from app.models import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def database_url() -> str:
    settings = Settings()
    if settings.app_env == "test":
        if settings.test_database_url is None:
            raise RuntimeError("TEST_DATABASE_URL is required when APP_ENV=test")
        url = settings.test_database_url.get_secret_value()
        parsed = urlsplit(url)
        if not (
            parsed.scheme == "postgresql+psycopg"
            and parsed.hostname == "127.0.0.1"
            and parsed.port == 55433
            and parsed.path == "/reportlink_test"
            and parsed.username == "reportlink_test"
        ):
            raise RuntimeError(
                "Test migrations require the isolated loopback reportlink_test database"
            )
        return url
    if settings.database_url is None:
        raise RuntimeError("DATABASE_URL is required for migrations")
    return settings.database_url.get_secret_value()


def run_migrations_offline() -> None:
    context.configure(
        url=database_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    section = config.get_section(config.config_ini_section) or {}
    section["sqlalchemy.url"] = database_url()
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 2},
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
