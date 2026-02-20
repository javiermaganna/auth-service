from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class User:
    email: str
    password_hash: str
    id: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.utcnow)

    def to_dict(self) -> dict:
        return {
            "email": self.email,
            "password_hash": self.password_hash,
            "created_at": self.created_at,
        }
