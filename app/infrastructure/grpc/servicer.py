import grpc
from app.infrastructure.grpc import auth_pb2, auth_pb2_grpc
from app.application.usecases.usecases import (
    RegisterUseCase,
    LoginUseCase,
    ValidateTokenUseCase,
    LogoutUseCase,
)


class AuthServicer(auth_pb2_grpc.AuthServiceServicer):
    def __init__(
        self,
        register_uc: RegisterUseCase,
        login_uc: LoginUseCase,
        validate_uc: ValidateTokenUseCase,
        logout_uc: LogoutUseCase,
    ):
        self.register_uc = register_uc
        self.login_uc = login_uc
        self.validate_uc = validate_uc
        self.logout_uc = logout_uc

    def Register(self, request, context):
        try:
            user = self.register_uc.execute(request.email, request.password)
            return auth_pb2.RegisterResponse(
                user_id=user.id,
                created_at=user.created_at.isoformat(),
            )
        except ValueError as e:
            context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
            context.set_details(str(e))
            return auth_pb2.RegisterResponse()

    def Login(self, request, context):
        try:
            token, expires_in = self.login_uc.execute(request.email, request.password)
            return auth_pb2.LoginResponse(
                access_token=token,
                expires_in=expires_in,
            )
        except ValueError as e:
            context.set_code(grpc.StatusCode.UNAUTHENTICATED)
            context.set_details(str(e))
            return auth_pb2.LoginResponse()

    def ValidateToken(self, request, context):
        is_valid, user_id = self.validate_uc.execute(request.token)
        if not is_valid:
            context.set_code(grpc.StatusCode.UNAUTHENTICATED)
            context.set_details("Invalid or expired token")
        return auth_pb2.ValidateTokenResponse(is_valid=is_valid, user_id=user_id)

    def Logout(self, request, context):
        status = self.logout_uc.execute(request.token)
        return auth_pb2.LogoutResponse(status=status)
