"""Application settings loaded from environment variables."""

from __future__ import annotations

from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for the TrueLens API."""

    app_name: str = "TrueLens API"
    app_env: str = "development"
    api_version: str = "v1"
    backend_cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    mongodb_uri: str = "mongodb://localhost:27017"
    mongodb_db_name: str = "truelens"

    jwt_secret_key: str = "change-me-in-development-only"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60

    auth_cookie_name: str = "access_token"
    auth_cookie_secure: bool = False
    auth_cookie_samesite: str = "lax"

    model_cache_dir: str = "./ml_models"
    max_image_upload_mb: int = 10
    report_output_dir: str = "./generated_reports"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @model_validator(mode="after")
    def validate_production_secrets(self) -> Settings:
        """Prevent accidental production boot with the development JWT secret."""

        if (
            self.app_env.lower() == "production"
            and self.jwt_secret_key == "change-me-in-development-only"
        ):
            raise ValueError("JWT_SECRET_KEY must be set in production.")
        return self

    @property
    def api_prefix(self) -> str:
        """Return the versioned API prefix."""

        return f"/api/{self.api_version}"

    @property
    def cors_origins(self) -> list[str]:
        """Return comma-separated CORS origins as a list for FastAPI."""

        return [
            origin.strip()
            for origin in self.backend_cors_origins.split(",")
            if origin.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    """Return cached settings for dependency injection."""

    return Settings()
