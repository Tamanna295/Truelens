from datetime import timedelta

import pytest

from app.auth.jwt_handler import TokenDecodeError, create_access_token
from app.auth.jwt_handler import decode_access_token
from app.core.config import Settings


def test_create_and_decode_access_token_round_trip() -> None:
    settings = Settings(jwt_secret_key="test-secret")

    token = create_access_token(
        "user@example.com",
        settings=settings,
        expires_delta=timedelta(minutes=5),
    )
    payload = decode_access_token(token, settings=settings)

    assert payload["sub"] == "user@example.com"
    assert payload["type"] == "access"


def test_decode_access_token_rejects_invalid_token() -> None:
    settings = Settings(jwt_secret_key="test-secret")

    with pytest.raises(TokenDecodeError):
        decode_access_token("not-a-token", settings=settings)
