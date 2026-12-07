from typing import Literal
from urllib.parse import urlsplit

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Environment-driven settings for the backend foundation."""

    model_config = SettingsConfigDict(
        case_sensitive=False,
        extra="ignore",
        env_file=".env",
        env_file_encoding="utf-8",
        populate_by_name=True,
    )

    app_name: str = Field(default="ReportLink API", min_length=1, validation_alias="APP_NAME")
    app_version: str = Field(default="development", min_length=1, validation_alias="APP_VERSION")
    app_env: Literal["development", "test", "production"] = Field(
        default="development", validation_alias="APP_ENV"
    )
    database_url: SecretStr | None = Field(default=None, validation_alias="DATABASE_URL")
    test_database_url: SecretStr | None = Field(default=None, validation_alias="TEST_DATABASE_URL")
    auth_jwt_secret: SecretStr | None = Field(default=None, validation_alias="AUTH_JWT_SECRET")
    auth_token_lifetime_seconds: int = Field(
        default=3600, ge=60, le=86400, validation_alias="AUTH_TOKEN_LIFETIME_SECONDS"
    )
    auth_token_issuer: str = Field(
        default="reportlink-api", min_length=1, validation_alias="AUTH_TOKEN_ISSUER"
    )
    auth_token_audience: str = Field(
        default="reportlink-client", min_length=1, validation_alias="AUTH_TOKEN_AUDIENCE"
    )
    auth_login_rate_limit: int = Field(
        default=10, ge=1, le=1000, validation_alias="AUTH_LOGIN_RATE_LIMIT"
    )
    auth_login_rate_window_seconds: int = Field(
        default=60, ge=1, le=3600, validation_alias="AUTH_LOGIN_RATE_WINDOW_SECONDS"
    )
    nlp_service_url: str | None = Field(default=None, validation_alias="NLP_SERVICE_URL")
    nlp_similarity_threshold: float | None = Field(
        default=None, ge=0.0, le=1.0, validation_alias="NLP_SIMILARITY_THRESHOLD"
    )
    nlp_service_timeout_seconds: float = Field(
        default=2.0, gt=0.0, le=10.0, validation_alias="NLP_SERVICE_TIMEOUT_SECONDS"
    )
    nlp_processing_enabled: bool = Field(default=False, validation_alias="NLP_PROCESSING_ENABLED")

    @model_validator(mode="after")
    def validate_production_auth_secret(self):
        if self.app_env == "production":
            secret = self.auth_jwt_secret.get_secret_value() if self.auth_jwt_secret else ""
            lowered_secret = secret.strip().lower()
            if (
                len(secret.encode("utf-8")) < 32
                or lowered_secret in {"change-me", "replace-me", "development-secret", "secret"}
                or lowered_secret.startswith(("replace-", "change-me-", "development-secret-"))
            ):
                raise ValueError(
                    "production requires a configured, strong authentication signing secret"
                )
        if self.nlp_processing_enabled and (
            not self.nlp_service_url or self.nlp_similarity_threshold is None
        ):
            raise ValueError(
                "enabled NLP processing requires a service URL and an explicit threshold"
            )
        if self.nlp_processing_enabled:
            service = urlsplit(self.nlp_service_url)
            database_url = self.database_url.get_secret_value() if self.database_url else ""
            database = urlsplit(database_url)
            disposable_database = (
                database.scheme == "postgresql+psycopg"
                and database.username == "reportlink_test"
                and database.path == "/reportlink_test"
                and (
                    (database.hostname == "127.0.0.1" and database.port == 55433)
                    or (database.hostname == "postgres-nlp-test" and database.port == 5432)
                )
            )
            if (
                self.app_env != "test"
                or not disposable_database
                or service.scheme != "http"
                or service.hostname not in {"nlp", "private-nlp", "localhost", "127.0.0.1"}
                or service.username is not None
                or service.password is not None
                or service.query
                or service.fragment
            ):
                raise ValueError(
                    "NLP processing is restricted to a private service and disposable test database"
                )
        return self


__all__ = ["Settings"]
