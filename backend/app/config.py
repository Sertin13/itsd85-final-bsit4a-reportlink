from typing import Literal

from pydantic import Field, SecretStr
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


__all__ = ["Settings"]
