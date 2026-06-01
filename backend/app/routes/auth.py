"""Authentication API routes."""

from __future__ import annotations

from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException, Response, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.auth.dependencies import get_current_user
from app.auth.jwt_handler import create_access_token
from app.core.config import Settings, get_settings
from app.models.user import TokenResponse, UserCreate, UserLogin, UserPublic
from app.services.db import get_database, mongodb_service
from app.services.user_service import (
    InvalidCredentialsError,
    UserAlreadyExistsError,
    authenticate_user,
    create_user,
)
from app.utils.security import PasswordValidationError

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=UserPublic,
    status_code=status.HTTP_201_CREATED,
)
async def register_user(
    payload: UserCreate,
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
) -> UserPublic:
    """Register a new user account."""

    try:
        await mongodb_service.ensure_indexes()
        return await create_user(database, payload)
    except UserAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc
    except PasswordValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc


@router.post("/login", response_model=TokenResponse)
async def login_user(
    payload: UserLogin,
    response: Response,
    database: Annotated[AsyncIOMotorDatabase[Any], Depends(get_database)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> TokenResponse:
    """Authenticate a user and return a stateless JWT."""

    try:
        user = await authenticate_user(database, payload)
    except InvalidCredentialsError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        ) from exc

    access_token = create_access_token(user.email, settings)
    expires_in = settings.access_token_expire_minutes * 60
    response.set_cookie(
        key=settings.auth_cookie_name,
        value=access_token,
        httponly=True,
        secure=settings.auth_cookie_secure,
        samesite=settings.auth_cookie_samesite,
        max_age=expires_in,
    )

    return TokenResponse(
        access_token=access_token,
        expires_in=expires_in,
        user=user,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout_user(
    response: Response,
    settings: Annotated[Settings, Depends(get_settings)],
) -> Response:
    """Clear the auth cookie on clients that use cookie-based auth."""

    response.delete_cookie(key=settings.auth_cookie_name)
    return response


@router.get("/me", response_model=UserPublic)
async def read_current_user(
    current_user: Annotated[UserPublic, Depends(get_current_user)],
) -> UserPublic:
    """Return the current authenticated user."""

    return current_user
