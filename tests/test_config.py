import pytest

from app.core.config import Settings


def test_settings_parse_comma_separated_cors_origins() -> None:
    settings = Settings(
        backend_cors_origins="http://localhost:5173,http://localhost:3000"
    )

    assert settings.cors_origins == [
        "http://localhost:5173",
        "http://localhost:3000",
    ]


def test_settings_reject_default_jwt_secret_in_production() -> None:
    with pytest.raises(ValueError):
        Settings(
            app_env="production",
            jwt_secret_key="change-me-in-development-only",
        )
