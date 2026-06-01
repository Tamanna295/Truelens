"""Authentication dependencies for protected FastAPI routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.jwt_handler import TokenDecodeError, decode_access_token
from app.core.config import Settings, get_settings
from app.models.user import UserPublic
from app.services.db import get_database
from app.services.user_service import get_user_by_email

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login",
    auto_error=False,
)


async def get_current_user(
    request: Request,
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
    settings: Annotated[Settings, Depends(get_settings)],
    bearer_token: Annotated[str | None, Depends(oauth2_scheme)],
) -> UserPublic:
    """Return the current authenticated user from bearer token or cookie."""

    cookie_token = request.cookies.get(settings.auth_cookie_name)
    token = bearer_token or cookie_token
    if token is None:
        raise _credentials_error()

    try:
        payload = decode_access_token(token, settings)
    except TokenDecodeError as exc:
        raise _credentials_error() from exc

    user = await get_user_by_email(database, str(payload["sub"]))
    if user is None or not user.is_active:
        raise _credentials_error()

    return user


def _credentials_error() -> HTTPException:
    """Build the standard authentication failure response."""

    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )
