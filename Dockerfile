FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Generate gRPC stubs from proto
RUN python -m grpc_tools.protoc \
    -I proto \
    --python_out=app/infrastructure/grpc \
    --grpc_python_out=app/infrastructure/grpc \
    proto/auth.proto

# Fix relative imports in generated files
RUN sed -i 's/import auth_pb2/from app.infrastructure.grpc import auth_pb2/' \
    app/infrastructure/grpc/auth_pb2_grpc.py

# Create __init__.py for the grpc package
RUN touch app/__init__.py \
    app/domain/__init__.py \
    app/domain/entities/__init__.py \
    app/domain/services/__init__.py \
    app/application/__init__.py \
    app/application/usecases/__init__.py \
    app/application/ports/__init__.py \
    app/infrastructure/__init__.py \
    app/infrastructure/grpc/__init__.py \
    app/infrastructure/persistence/__init__.py \
    app/infrastructure/cache/__init__.py \
    app/infrastructure/security/__init__.py \
    app/infrastructure/config/__init__.py

EXPOSE 50051

CMD ["python", "main.py"]
