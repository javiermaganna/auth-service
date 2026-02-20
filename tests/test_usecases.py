"""
Unit tests for auth microservice.
Run inside container: docker exec -it auth-service pytest
"""
import sys
import os

# Ensure app module is importable
sys.path.insert(0, "/app")

import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

from app.domain.entities.user import User
from app.application.usecases.usecases import (
    RegisterUseCase,
    LoginUseCase,
    ValidateTokenUseCase,
    LogoutUseCase,
)


# ─────────────────────────────────────────────
# Fixtures
# ─────────────────────────────────────────────

@pytest.fixture
def mock_user_repo():
    return MagicMock()


@pytest.fixture
def mock_cache():
    return MagicMock()


@pytest.fixture
def mock_security():
    sec = MagicMock()
    sec.hash_password.return_value = "$2b$hashed_password"
    sec.verify_password.return_value = True
    sec.create_token.return_value = ("valid.jwt.token", 3600)
    sec.decode_token.return_value = "user123"
    return sec


@pytest.fixture
def sample_user():
    return User(
        id="user123",
        email="test@example.com",
        password_hash="$2b$hashed_password",
        created_at=datetime(2024, 1, 1),
    )


# ─────────────────────────────────────────────
# REGISTER TESTS
# ─────────────────────────────────────────────

class TestRegister:
    def test_register_success(self, mock_user_repo, mock_security, sample_user):
        mock_user_repo.find_by_email.return_value = None
        mock_user_repo.save.return_value = sample_user

        uc = RegisterUseCase(mock_user_repo, mock_security)
        user = uc.execute("test@example.com", "password123")

        assert user.id == "user123"
        assert user.email == "test@example.com"
        mock_security.hash_password.assert_called_once_with("password123")
        mock_user_repo.save.assert_called_once()

    def test_register_email_already_exists(self, mock_user_repo, mock_security, sample_user):
        mock_user_repo.find_by_email.return_value = sample_user

        uc = RegisterUseCase(mock_user_repo, mock_security)
        with pytest.raises(ValueError, match="already registered"):
            uc.execute("test@example.com", "password123")

        mock_user_repo.save.assert_not_called()

    def test_register_invalid_email(self, mock_user_repo, mock_security):
        uc = RegisterUseCase(mock_user_repo, mock_security)
        with pytest.raises(ValueError, match="Invalid email"):
            uc.execute("not-an-email", "password123")

    def test_register_empty_email(self, mock_user_repo, mock_security):
        uc = RegisterUseCase(mock_user_repo, mock_security)
        with pytest.raises(ValueError, match="required"):
            uc.execute("", "password123")

    def test_register_empty_password(self, mock_user_repo, mock_security):
        uc = RegisterUseCase(mock_user_repo, mock_security)
        with pytest.raises(ValueError, match="required"):
            uc.execute("test@example.com", "")

    def test_register_short_password(self, mock_user_repo, mock_security):
        mock_user_repo.find_by_email.return_value = None
        uc = RegisterUseCase(mock_user_repo, mock_security)
        with pytest.raises(ValueError, match="at least 6"):
            uc.execute("test@example.com", "abc")


# ─────────────────────────────────────────────
# LOGIN TESTS
# ─────────────────────────────────────────────

class TestLogin:
    def test_login_success(self, mock_user_repo, mock_cache, mock_security, sample_user):
        mock_user_repo.find_by_email.return_value = sample_user
        mock_security.verify_password.return_value = True

        uc = LoginUseCase(mock_user_repo, mock_cache, mock_security)
        token, expires_in = uc.execute("test@example.com", "password123")

        assert token == "valid.jwt.token"
        assert expires_in == 3600
        mock_cache.set_token.assert_called_once_with("valid.jwt.token", "user123", 3600)

    def test_login_wrong_password(self, mock_user_repo, mock_cache, mock_security, sample_user):
        mock_user_repo.find_by_email.return_value = sample_user
        mock_security.verify_password.return_value = False

        uc = LoginUseCase(mock_user_repo, mock_cache, mock_security)
        with pytest.raises(ValueError, match="Invalid credentials"):
            uc.execute("test@example.com", "wrongpassword")

        mock_cache.set_token.assert_not_called()

    def test_login_user_not_found(self, mock_user_repo, mock_cache, mock_security):
        mock_user_repo.find_by_email.return_value = None

        uc = LoginUseCase(mock_user_repo, mock_cache, mock_security)
        with pytest.raises(ValueError, match="Invalid credentials"):
            uc.execute("noone@example.com", "password123")

    def test_login_empty_credentials(self, mock_user_repo, mock_cache, mock_security):
        uc = LoginUseCase(mock_user_repo, mock_cache, mock_security)
        with pytest.raises(ValueError, match="required"):
            uc.execute("", "")


# ─────────────────────────────────────────────
# VALIDATE TOKEN TESTS
# ─────────────────────────────────────────────

class TestValidateToken:
    def test_validate_valid_token(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = "user123"
        mock_cache.get_user_id.return_value = "user123"

        uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = uc.execute("valid.jwt.token")

        assert is_valid is True
        assert user_id == "user123"

    def test_validate_expired_token(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = None  # JWT expired

        uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = uc.execute("expired.jwt.token")

        assert is_valid is False
        assert user_id == ""

    def test_validate_token_not_in_cache(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = "user123"
        mock_cache.get_user_id.return_value = None  # Not in Redis (logged out)

        uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = uc.execute("valid.but.logged.out.token")

        assert is_valid is False
        assert user_id == ""

    def test_validate_empty_token(self, mock_cache, mock_security):
        uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = uc.execute("")

        assert is_valid is False
        assert user_id == ""
        mock_security.decode_token.assert_not_called()

    def test_validate_invalid_token_string(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = None

        uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = uc.execute("not.a.valid.token")

        assert is_valid is False


# ─────────────────────────────────────────────
# LOGOUT TESTS
# ─────────────────────────────────────────────

class TestLogout:
    def test_logout_success(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = "user123"

        uc = LogoutUseCase(mock_cache, mock_security)
        status = uc.execute("valid.jwt.token")

        assert status == "logged_out"
        mock_cache.delete_token.assert_called_once_with("valid.jwt.token")

    def test_logout_already_invalidated_token(self, mock_cache, mock_security):
        # Token exists in JWT (not expired) but was already removed from Redis
        mock_security.decode_token.return_value = "user123"
        mock_cache.delete_token.return_value = None  # Redis returns 0 deletes - no error

        uc = LogoutUseCase(mock_cache, mock_security)
        status = uc.execute("already.logged.out.token")

        # Should not raise, just silently succeed
        assert status == "logged_out"

    def test_logout_invalid_token(self, mock_cache, mock_security):
        mock_security.decode_token.return_value = None

        uc = LogoutUseCase(mock_cache, mock_security)
        status = uc.execute("garbage.token")

        assert status == "invalid_token"
        mock_cache.delete_token.assert_not_called()

    def test_logout_empty_token(self, mock_cache, mock_security):
        uc = LogoutUseCase(mock_cache, mock_security)
        status = uc.execute("")

        assert status == "invalid_token"
        mock_cache.delete_token.assert_not_called()

    def test_token_unusable_after_logout(self, mock_cache, mock_security):
        """After logout, ValidateToken should fail since token is removed from Redis."""
        mock_security.decode_token.return_value = "user123"
        mock_cache.get_user_id.return_value = None  # Simulates post-logout state

        validate_uc = ValidateTokenUseCase(mock_cache, mock_security)
        is_valid, user_id = validate_uc.execute("logged.out.token")

        assert is_valid is False
