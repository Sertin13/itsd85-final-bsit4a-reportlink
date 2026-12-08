import pytest
from pydantic import SecretStr

import tests.e2e_seed as e2e_seed
from tests.database_guard import UnsafeTestDatabaseError


def test_fixture_seeding_rejects_non_test_environment_before_connecting(monkeypatch):
    class DevelopmentSettings:
        app_env = "development"
        database_url = None
        test_database_url = None

    def fail_if_connected(*args, **kwargs):
        pytest.fail("unsafe seed configuration attempted a database connection")

    monkeypatch.setattr(e2e_seed, "Settings", DevelopmentSettings)
    monkeypatch.setattr(e2e_seed, "create_engine", fail_if_connected)
    monkeypatch.setenv("REPORTLINK_E2E_SEED_ENABLED", "true")

    with pytest.raises(UnsafeTestDatabaseError):
        e2e_seed.seed_synthetic_accounts(
            password="synthetic-password-long-enough", suffix="a1b2c3d4"
        )


def test_fixture_seeding_verifies_database_identity_before_writes(monkeypatch):
    class TestSettings:
        app_env = "test"
        database_url = SecretStr(
            "postgresql+psycopg://reportlink_test:synthetic@127.0.0.1:55433/reportlink_test"
        )
        test_database_url = SecretStr(
            "postgresql+psycopg://reportlink_test:synthetic@127.0.0.1:55433/reportlink_test"
        )

    class FakeEngine:
        disposed = False

        def dispose(self):
            self.disposed = True

    engine = FakeEngine()

    def fail_identity_check(_engine):
        raise UnsafeTestDatabaseError("synthetic identity failure")

    def fail_if_write_session(*args, **kwargs):
        pytest.fail("fixture writes started before database identity verification")

    monkeypatch.setattr(e2e_seed, "Settings", TestSettings)
    monkeypatch.setattr(e2e_seed, "create_engine", lambda *_args, **_kwargs: engine)
    monkeypatch.setattr(e2e_seed, "verify_database_identity", fail_identity_check)
    monkeypatch.setattr(e2e_seed, "Session", fail_if_write_session)
    monkeypatch.setenv("REPORTLINK_E2E_SEED_ENABLED", "true")

    with pytest.raises(UnsafeTestDatabaseError):
        e2e_seed.seed_synthetic_accounts(
            password="synthetic-password-long-enough", suffix="a1b2c3d4"
        )
