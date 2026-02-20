import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import grpc
from concurrent import futures
import time

from app.infrastructure.grpc import auth_pb2_grpc
from app.infrastructure.grpc.servicer import AuthServicer
from app.infrastructure.persistence.mongo_repository import MongoUserRepository
from app.infrastructure.cache.redis_cache import RedisCache
from app.infrastructure.security.security import BcryptJWTSecurity
from app.infrastructure.config.config import Config
from app.application.usecases.usecases import (
    RegisterUseCase,
    LoginUseCase,
    ValidateTokenUseCase,
    LogoutUseCase,
)


def serve():
    config = Config()

    # Infrastructure adapters
    user_repo = MongoUserRepository(config.MONGO_URI, config.MONGO_DB)
    cache = RedisCache(config.REDIS_URI)
    security = BcryptJWTSecurity(config.JWT_SECRET, config.TOKEN_EXPIRE_SECONDS)

    # Use cases
    register_uc = RegisterUseCase(user_repo, security)
    login_uc = LoginUseCase(user_repo, cache, security)
    validate_uc = ValidateTokenUseCase(cache, security)
    logout_uc = LogoutUseCase(cache, security)

    # gRPC server
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    auth_pb2_grpc.add_AuthServiceServicer_to_server(
        AuthServicer(register_uc, login_uc, validate_uc, logout_uc),
        server,
    )

    listen_addr = f"[::]:{config.GRPC_PORT}"
    server.add_insecure_port(listen_addr)
    server.start()
    print(f"Auth gRPC server started on port {config.GRPC_PORT}")

    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        server.stop(0)


if __name__ == "__main__":
    serve()
