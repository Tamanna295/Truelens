import pytest

from app.utils.security import PasswordValidationError
from app.utils.security import hash_password, validate_password_strength
from app.utils.security import verify_password


def test_hash_password_verifies_original_password() -> None:
    hashed_password = hash_password("SecurePass123")

    assert hashed_password != "SecurePass123"
    assert verify_password("SecurePass123", hashed_password)
    assert not verify_password("WrongPass123", hashed_password)


def test_validate_password_strength_rejects_weak_password() -> None:
    with pytest.raises(PasswordValidationError):
        validate_password_strength("weak")
