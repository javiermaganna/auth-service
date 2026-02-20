from typing import Optional
import redis

from app.application.ports.ports import CachePort


class RedisCache(CachePort):
    def __init__(self, redis_uri: str):
        self.client = redis.from_url(redis_uri, decode_responses=True)

    def set_token(self, token: str, user_id: str, expires_in: int) -> None:
        self.client.setex(f"token:{token}", expires_in, user_id)

    def get_user_id(self, token: str) -> Optional[str]:
        return self.client.get(f"token:{token}")

    def delete_token(self, token: str) -> None:
        self.client.delete(f"token:{token}")
