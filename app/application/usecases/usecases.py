from app.domain.entities.user import User
from app.domain.services.validation import UserValidationService
from app.application.ports.ports import UserRepositoryPort, CachePort, SecurityPort


class RegisterUseCase:
    def __init__(self, user_repo: UserRepositoryPort, security: SecurityPort):
        self.user_repo = user_repo
        self.security = security

    def execute(self, email: str, password: str) -> User:
        if not email or not password:
            raise ValueError("Email and password are required")
        if not UserValidationService.validate_email(email):
            raise ValueError("Invalid email format")
        if not UserValidationService.validate_password(password):
            raise ValueError("Password must be at least 6 characters")

        existing = self.user_repo.find_by_email(email)
        if existing:
            raise ValueError("Email already registered")

        password_hash = self.security.hash_password(password)
        user = User(email=email, password_hash=password_hash)
        return self.user_repo.save(user)


class LoginUseCase:
    def __init__(self, user_repo: UserRepositoryPort, cache: CachePort, security: SecurityPort):
        self.user_repo = user_repo
        self.cache = cache
        self.security = security

    def execute(self, email: str, password: str) -> tuple[str, int]:
        if not email or not password:
            raise ValueError("Email and password are required")

        user = self.user_repo.find_by_email(email)
        if not user:
            raise ValueError("Invalid credentials")

        if not self.security.verify_password(password, user.password_hash):
            raise ValueError("Invalid credentials")

        token, expires_in = self.security.create_token(user.id)
        self.cache.set_token(token, user.id, expires_in)
        return token, expires_in


class ValidateTokenUseCase:
    def __init__(self, cache: CachePort, security: SecurityPort):
        self.cache = cache
        self.security = security

    def execute(self, token: str) -> tuple[bool, str]:
        if not token:
            return False, ""

        user_id = self.security.decode_token(token)
        if not user_id:
            return False, ""

        cached_user_id = self.cache.get_user_id(token)
        if not cached_user_id:
            return False, ""

        return True, user_id


class LogoutUseCase:
    def __init__(self, cache: CachePort, security: SecurityPort):
        self.cache = cache
        self.security = security

    def execute(self, token: str) -> str:
        if not token:
            return "invalid_token"

        user_id = self.security.decode_token(token)
        if not user_id:
            return "invalid_token"

        self.cache.delete_token(token)
        return "logged_out"
