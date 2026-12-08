import os
from dataclasses import dataclass
from urllib.parse import urlsplit

DISPOSABLE_DATABASE = "reportlink_test"
DISPOSABLE_ROLE = "reportlink_test"
DISPOSABLE_MARKER = "reportlink-checkpoint18-v1"
BLOCKED_DATABASE_URL = "postgresql+psycopg://blocked:blocked@127.0.0.1:1/reportlink_test"


class UnsafeTestDatabaseError(ValueError):
    """The configured test database cannot be proven disposable."""


@dataclass(frozen=True)
class DatabaseIdentity:
    database_name: str
    role_name: str
    disposable_marker: str | None
    is_database_owner: bool
    is_superuser: bool
    can_create_roles: bool
    can_create_databases: bool
    can_replicate: bool
    is_template: bool


def validate_test_database_url(configured: str | None) -> str:
    if not configured:
        raise UnsafeTestDatabaseError("TEST_DATABASE_URL is required")

    try:
        parts = urlsplit(configured)
        port = parts.port
    except ValueError as exc:
        raise UnsafeTestDatabaseError("TEST_DATABASE_URL is invalid") from exc

    if not (
        parts.scheme == "postgresql+psycopg"
        and parts.hostname == "127.0.0.1"
        and port == 55433
        and parts.path == f"/{DISPOSABLE_DATABASE}"
        and parts.username == DISPOSABLE_ROLE
        and bool(parts.password)
        and not parts.query
        and not parts.fragment
    ):
        raise UnsafeTestDatabaseError(
            "TEST_DATABASE_URL must target the disposable loopback database"
        )
    return configured


def validate_database_identity(identity: DatabaseIdentity) -> None:
    if not (
        identity.database_name == DISPOSABLE_DATABASE
        and identity.role_name == DISPOSABLE_ROLE
        and identity.disposable_marker == DISPOSABLE_MARKER
        and identity.is_database_owner
        and not identity.is_superuser
        and not identity.can_create_roles
        and not identity.can_create_databases
        and not identity.can_replicate
        and not identity.is_template
    ):
        raise UnsafeTestDatabaseError(
            "connected PostgreSQL identity is not the disposable test database"
        )


def validate_test_database_configuration(
    test_url: str | None, default_database_url: str | None
) -> str:
    try:
        safe_test_url = validate_test_database_url(test_url)
        safe_default_url = validate_test_database_url(default_database_url)
    except UnsafeTestDatabaseError:
        os.environ["DATABASE_URL"] = BLOCKED_DATABASE_URL
        raise

    if safe_default_url != safe_test_url:
        os.environ["DATABASE_URL"] = BLOCKED_DATABASE_URL
        raise UnsafeTestDatabaseError(
            "DATABASE_URL and TEST_DATABASE_URL must identify the same disposable database"
        )
    return safe_test_url
