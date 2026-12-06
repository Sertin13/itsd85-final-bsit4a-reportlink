import pytest
from pydantic import ValidationError

from app.config import Settings


def test_settings_have_safe_development_defaults(monkeypatch):
    for name in ("APP_NAME", "APP_VERSION", "APP_ENV"):
        monkeypatch.delenv(name, raising=False)

    settings = Settings(_env_file=None)

    assert settings.app_name == "ReportLink API"
    assert settings.app_version == "development"
    assert settings.app_env == "development"


def test_settings_read_environment_values(monkeypatch):
    monkeypatch.setenv("APP_NAME", "Campus Reports")
    monkeypatch.setenv("APP_VERSION", "test-build")
    monkeypatch.setenv("APP_ENV", "test")

    settings = Settings(_env_file=None)

    assert settings.app_name == "Campus Reports"
    assert settings.app_version == "test-build"
    assert settings.app_env == "test"


def test_settings_reject_unknown_environment(monkeypatch):
    monkeypatch.setenv("APP_ENV", "staging")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_settings_reject_empty_application_name(monkeypatch):
    monkeypatch.setenv("APP_NAME", "")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_production_settings_require_a_strong_authentication_secret():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="production")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="production", auth_jwt_secret="short")
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="production", auth_jwt_secret="replace-me-" + "x" * 32)


def test_development_does_not_supply_an_insecure_authentication_fallback():
    settings = Settings(_env_file=None, app_env="development")

    assert settings.auth_jwt_secret is None
    assert settings.auth_token_lifetime_seconds == 3600
    assert settings.auth_login_rate_limit == 10


def test_settings_read_a_local_env_file(tmp_path, monkeypatch):
    monkeypatch.delenv("APP_NAME", raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text("APP_NAME=Local Example\nAPP_ENV=test\n", encoding="utf-8")

    settings = Settings(_env_file=env_file)

    assert settings.app_name == "Local Example"
    assert settings.app_env == "test"
