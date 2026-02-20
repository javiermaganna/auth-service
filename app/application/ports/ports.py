from abc import ABC, abstractmethod
from typing import Optional
from app.domain.entities.user import User


class UserRepositoryPort(ABC):
    @abstractmethod
    def save(self, user: User) -> User:
        pass

    @abstractmethod
    def find_by_email(self, email: str) -> Optional[User]:
        pass

    @abstractmethod
    def find_by_id(self, user_id: str) -> Optional[User]:
        pass


class CachePort(ABC):
    @abstractmethod
    def set_token(self, token: str, user_id: str, expires_in: int) -> None:
        pass

    @abstractmethod
    def get_user_id(self, token: str) -> Optional[str]:
        pass

    @abstractmethod
    def delete_token(self, token: str) -> None:
        pass


class SecurityPort(ABC):
    @abstractmethod
    def hash_password(self, password: str) -> str:
        pass

    @abstractmethod
    def verify_password(self, plain: str, hashed: str) -> bool:
        pass

    @abstractmethod
    def create_token(self, user_id: str) -> tuple[str, int]:
        pass

    @abstractmethod
    def decode_token(self, token: str) -> Optional[str]:
        pass
