import os


class Config:
    MONGO_URI: str = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    MONGO_DB: str = os.getenv("MONGO_DB", "authdb")
    REDIS_URI: str = os.getenv("REDIS_URI", "redis://localhost:6379")
    JWT_SECRET: str = os.getenv("JWT_SECRET", "supersecretkey")
    TOKEN_EXPIRE_SECONDS: int = int(os.getenv("TOKEN_EXPIRE_SECONDS", "3600"))
    GRPC_PORT: int = int(os.getenv("GRPC_PORT", "50051"))
