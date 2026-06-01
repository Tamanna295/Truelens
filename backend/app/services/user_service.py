"""User persistence and authentication service."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo.errors import DuplicateKeyError

from app.models.user import UserCreate, UserLogin, UserPublic
from app.utils.security import (
    hash_password,
    validate_password_strength,
    verify_password,
)


class UserAlreadyExistsError(ValueError):
    """Raised when registering an email that already exists."""


class InvalidCredentialsError(ValueError):
    """Raised when login credentials do not match an active user."""


def serialize_user(document: dict[str, Any]) -> UserPublic:
    """Convert a MongoDB user document into a public response model."""

    return UserPublic(
        id=str(document["_id"]),
        email=document["email"],
        full_name=document["full_name"],
        is_active=bool(document.get("is_active", True)),
        created_at=document["created_at"],
    )


async def create_user(
    database: AsyncIOMotorDatabase[Any],
    payload: UserCreate,
) -> UserPublic:
    """Create a new user with a unique normalized email."""

    validate_password_strength(payload.password)
    now = datetime.now(timezone.utc)
    document = {
        "email": payload.email.lower(),
        "full_name": payload.full_name.strip(),
        "hashed_password": hash_password(payload.password),
        "is_active": True,
        "created_at": now,
        "updated_at": now,
    }

    try:
        result = await database["users"].insert_one(document)
    except DuplicateKeyError as exc:
        raise UserAlreadyExistsError("A user with this email already exists.") from exc

    document["_id"] = result.inserted_id
    return serialize_user(document)


async def get_user_by_email(
    database: AsyncIOMotorDatabase[Any],
    email: str,
) -> UserPublic | None:
    """Fetch one active user by normalized email."""

    document = await database["users"].find_one({"email": email.lower()})
    if document is None:
        return None
    return serialize_user(document)


async def authenticate_user(
    database: AsyncIOMotorDatabase[Any],
    payload: UserLogin,
) -> UserPublic:
    """Validate login credentials and return the authenticated user."""

    document = await database["users"].find_one({"email": payload.email.lower()})
    if document is None or not document.get("is_active", True):
        raise InvalidCredentialsError("Invalid email or password.")

    if not verify_password(payload.password, document["hashed_password"]):
        raise InvalidCredentialsError("Invalid email or password.")

    return serialize_user(document)
