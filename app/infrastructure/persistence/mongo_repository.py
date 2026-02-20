from typing import Optional
from datetime import datetime
from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError
from bson import ObjectId

from app.domain.entities.user import User
from app.application.ports.ports import UserRepositoryPort


class MongoUserRepository(UserRepositoryPort):
    def __init__(self, mongo_uri: str, db_name: str = "authdb"):
        self.client = MongoClient(mongo_uri)
        self.db = self.client[db_name]
        self.collection = self.db["users"]
        self.collection.create_index("email", unique=True)

    def save(self, user: User) -> User:
        doc = user.to_dict()
        try:
            result = self.collection.insert_one(doc)
            user.id = str(result.inserted_id)
            return user
        except DuplicateKeyError:
            raise ValueError("Email already registered")

    def find_by_email(self, email: str) -> Optional[User]:
        doc = self.collection.find_one({"email": email})
        if not doc:
            return None
        return self._doc_to_user(doc)

    def find_by_id(self, user_id: str) -> Optional[User]:
        try:
            doc = self.collection.find_one({"_id": ObjectId(user_id)})
        except Exception:
            return None
        if not doc:
            return None
        return self._doc_to_user(doc)

    def _doc_to_user(self, doc: dict) -> User:
        user = User(
            email=doc["email"],
            password_hash=doc["password_hash"],
            id=str(doc["_id"]),
            created_at=doc.get("created_at", datetime.utcnow()),
        )
        return user
