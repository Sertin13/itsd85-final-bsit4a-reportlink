import pytest
from pydantic import ValidationError

from app.config import Settings


def test_nlp_processing_is_disabled_by_default():
    settings = Settings(_env_file=None)

    assert settings.nlp_processing_enabled is False
    assert settings.nlp_similarity_threshold is None


@pytest.mark.parametrize(
    "environment,url",
    [
        ("development", "http://nlp:8080"),
        ("production", "http://nlp:8080"),
        ("test", "https://nlp.example.com"),
        ("test", "http://user:password@nlp:8080"),
    ],
)
def test_nlp_processing_rejects_unapproved_or_non_private_configurations(environment, url):
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env=environment,
            nlp_processing_enabled=True,
            nlp_service_url=url,
            nlp_similarity_threshold=0.70,
        )


def test_nlp_processing_accepts_private_test_service_with_explicit_threshold():
    settings = Settings(
        _env_file=None,
        app_env="test",
        database_url="postgresql+psycopg://reportlink_test@127.0.0.1:55433/reportlink_test",
        nlp_processing_enabled=True,
        nlp_service_url="http://nlp:8080",
        nlp_similarity_threshold=0.70,
    )

    assert settings.nlp_processing_enabled is True
    assert settings.nlp_similarity_threshold == 0.70


def test_enabled_nlp_requires_explicit_threshold_and_service_url():
    with pytest.raises(ValidationError):
        Settings(_env_file=None, app_env="test", nlp_processing_enabled=True)


@pytest.mark.parametrize(
    "database_url",
    [
        "postgresql+psycopg://reportlink_test@production-db:5432/reportlink_test",
        "postgresql+psycopg://reportlink_test@127.0.0.1:55432/reportlink_dev",
        "postgresql+psycopg://reportlink_test@127.0.0.1:5432/reportlink_test",
    ],
)
def test_nlp_processing_rejects_non_disposable_database_urls(database_url):
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="test",
            database_url=database_url,
            nlp_processing_enabled=True,
            nlp_service_url="http://nlp:8080",
            nlp_similarity_threshold=0.70,
        )
