"""Password hashing and validation helpers."""

from __future__ import annotations

import re

import bcrypt

PASSWORD_MIN_LENGTH = 8


class PasswordValidationError(ValueError):
    """Raised when a password does not satisfy project security policy."""


def hash_password(password: str) -> str:
    """Hash a plain password with bcrypt."""

    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plain password against a bcrypt hash."""

    try:
        return bcrypt.checkpw(
            plain_password.encode("utf-8"),
            hashed_password.encode("utf-8"),
        )
    except ValueError:
        return False


def validate_password_strength(password: str) -> None:
    """Enforce a minimal password policy for the MVP auth system."""

    if len(password) < PASSWORD_MIN_LENGTH:
        raise PasswordValidationError("Password must be at least 8 characters.")
    if not re.search(r"[A-Za-z]", password):
        raise PasswordValidationError("Password must include at least one letter.")
    if not re.search(r"\d", password):
        raise PasswordValidationError("Password must include at least one number.")
