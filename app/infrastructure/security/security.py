import os
from typing import Optional
import bcrypt
import jwt
from datetime import datetime, timedelta

from app.application.ports.ports import SecurityPort


class BcryptJWTSecurity(SecurityPort):
    def __init__(self, secret_key: str, token_expire_seconds: int = 3600):
        self.secret_key = secret_key
        self.token_expire_seconds = token_expire_seconds
        self.algorithm = "HS256"

    def hash_password(self, password: str) -> str:
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode("utf-8"), salt).decode("utf-8")

    def verify_password(self, plain: str, hashed: str) -> bool:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))

    def create_token(self, user_id: str) -> tuple[str, int]:
        expire = datetime.utcnow() + timedelta(seconds=self.token_expire_seconds)
        payload = {
            "sub": user_id,
            "exp": expire,
            "iat": datetime.utcnow(),
        }
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token, self.token_expire_seconds

    def decode_token(self, token: str) -> Optional[str]:
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload.get("sub")
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
