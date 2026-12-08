import os

import pytest
from pydantic import SecretStr

import tests.conftest as conftest
from tests.database_guard import (
    BLOCKED_DATABASE_URL,
    DatabaseIdentity,
    UnsafeTestDatabaseError,
    validate_database_identity,
    validate_test_database_configuration,
    validate_test_database_url,
)

TEST_URL = (
    "postgresql+psycopg://reportlink_test:synthetic-test-password@127.0.0.1:55433/reportlink_test"
)


def valid_identity(**changes):
    values = {
        "database_name": "reportlink_test",
        "role_name": "reportlink_test",
        "disposable_marker": "reportlink-checkpoint18-v1",
        "is_database_owner": True,
        "is_superuser": False,
        "can_create_roles": False,
        "can_create_databases": False,
        "can_replicate": False,
        "is_template": False,
    }
    values.update(changes)
    return DatabaseIdentity(**values)


def test_missing_test_database_url_fails_closed():
    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_url(None)


@pytest.mark.parametrize(
    "url",
    [
        "postgresql+psycopg://reportlink:secret@127.0.0.1:55432/reportlink_dev",
        "postgresql+psycopg://reportlink_test:secret@localhost:55433/reportlink_test",
        "postgresql+psycopg://other:secret@127.0.0.1:55433/reportlink_test",
        "postgresql+psycopg://reportlink_test:secret@127.0.0.1:55433/reportlink_dev",
        "postgresql+psycopg://reportlink_test:secret@127.0.0.1:55434/reportlink_test",
        "postgresql+psycopg://reportlink_test@127.0.0.1:55433/reportlink_test",
    ],
)
def test_wrong_test_database_url_fails_closed(url):
    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_url(url)


def test_valid_test_url_has_expected_disposable_identity():
    assert validate_test_database_url(TEST_URL) == TEST_URL


def test_docker_test_url_requires_explicit_isolated_test_mode(monkeypatch):
    docker_url = (
        "postgresql+psycopg://reportlink_test:synthetic-test-password"
        "@postgres-nlp-test:5432/reportlink_test"
    )
    monkeypatch.delenv("REPORTLINK_DOCKER_TEST_NETWORK", raising=False)
    monkeypatch.setenv("APP_ENV", "test")
    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_url(docker_url)

    monkeypatch.setenv("REPORTLINK_DOCKER_TEST_NETWORK", "true")
    assert validate_test_database_url(docker_url) == docker_url


def test_docker_test_url_is_rejected_outside_test_environment(monkeypatch):
    docker_url = (
        "postgresql+psycopg://reportlink_test:synthetic-test-password"
        "@postgres-nlp-test:5432/reportlink_test"
    )
    monkeypatch.setenv("REPORTLINK_DOCKER_TEST_NETWORK", "true")
    monkeypatch.setenv("APP_ENV", "production")
    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_url(docker_url)


def test_database_identity_requires_disposable_marker_and_safe_runtime_role():
    validate_database_identity(valid_identity())


@pytest.mark.parametrize(
    "identity",
    [
        valid_identity(database_name="reportlink_dev"),
        valid_identity(role_name="reportlink"),
        valid_identity(disposable_marker=None),
        valid_identity(is_database_owner=False),
        valid_identity(is_superuser=True),
        valid_identity(can_create_roles=True),
        valid_identity(can_create_databases=True),
        valid_identity(can_replicate=True),
        valid_identity(is_template=True),
    ],
)
def test_wrong_connected_database_identity_fails_closed(identity):
    with pytest.raises(UnsafeTestDatabaseError):
        validate_database_identity(identity)


def test_database_configuration_requires_default_and_test_urls_to_match():
    assert validate_test_database_configuration(TEST_URL, TEST_URL) == TEST_URL


def test_development_database_url_is_rejected_and_blocked(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
    )

    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_configuration(
            TEST_URL,
            "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
        )

    assert os.environ["DATABASE_URL"] == BLOCKED_DATABASE_URL


def test_invalid_test_url_blocks_default_database(monkeypatch):
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
    )

    with pytest.raises(UnsafeTestDatabaseError):
        validate_test_database_configuration(
            "postgresql+psycopg://reportlink:pw@127.0.0.1:55432/reportlink_dev",
            "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
        )

    assert "reportlink_dev" not in os.environ["DATABASE_URL"]


@pytest.mark.parametrize(
    "configured_url",
    [
        None,
        "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
    ],
)
def test_pytest_startup_blocks_default_database_when_test_config_is_missing_or_wrong(
    monkeypatch, configured_url
):
    class StubSettings:
        test_database_url = SecretStr(TEST_URL) if configured_url else None
        database_url = SecretStr(configured_url) if configured_url else None

    monkeypatch.setattr(conftest, "Settings", StubSettings)
    monkeypatch.setattr(conftest, "_VERIFIED_TEST_URL", None)
    monkeypatch.setattr(conftest, "_TEST_DATABASE_VERIFICATION_FAILED", False)
    monkeypatch.setenv(
        "DATABASE_URL",
        "postgresql+psycopg://reportlink:dev-secret@127.0.0.1:55432/reportlink_dev",
    )

    conftest.pytest_sessionstart(None)

    assert os.environ["DATABASE_URL"] == BLOCKED_DATABASE_URL
    assert conftest._TEST_DATABASE_VERIFICATION_FAILED is True


def test_pytest_startup_uses_only_database_with_verified_identity(monkeypatch):
    class StubSettings:
        test_database_url = SecretStr(TEST_URL)

    verified_urls = []
    monkeypatch.setattr(conftest, "Settings", StubSettings)
    monkeypatch.setattr(conftest, "_VERIFIED_TEST_URL", None)
    monkeypatch.setattr(conftest, "_TEST_DATABASE_VERIFICATION_FAILED", False)
    monkeypatch.setattr(conftest, "_verify_test_database_url", verified_urls.append)
    monkeypatch.setenv("DATABASE_URL", TEST_URL)

    monkeypatch.setattr(
        conftest.Settings,
        "database_url",
        SecretStr(TEST_URL),
        raising=False,
    )
    conftest.pytest_sessionstart(None)

    assert verified_urls == [TEST_URL]
    assert os.environ["DATABASE_URL"] == TEST_URL
    assert conftest._VERIFIED_TEST_URL == TEST_URL
    assert conftest._TEST_DATABASE_VERIFICATION_FAILED is False
