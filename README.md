# Auth Microservice

Microservicio de autenticación construido con arquitectura hexagonal (Ports & Adapters), utilizando **gRPC**, **MongoDB** y **Redis**.

## Stack

| Capa | Tecnología |
|------|-----------|
| Lenguaje | Python 3.11 |
| Protocolo | gRPC (puerto 50051) |
| Base de datos | MongoDB 7 |
| Cache / Sesiones | Redis 7 |
| Seguridad | bcrypt + JWT (HS256) |

---

## Ejecución rápida

```bash
docker compose up --build
```

El servicio estará disponible en `localhost:50051`.

---

## Variables de entorno

| Variable | Default | Descripción |
|----------|---------|-------------|
| `MONGO_URI` | `mongodb://mongo:27017` | URI de conexión a MongoDB |
| `MONGO_DB` | `authdb` | Nombre de la base de datos |
| `REDIS_URI` | `redis://redis:6379` | URI de conexión a Redis |
| `JWT_SECRET` | `changeme_supersecret_key_2024` | Clave para firmar tokens JWT |
| `TOKEN_EXPIRE_SECONDS` | `3600` | Tiempo de vida del token (segundos) |
| `GRPC_PORT` | `50051` | Puerto del servidor gRPC |

Puedes crear un archivo `.env` con tus propios valores.

---

## Generar stubs gRPC (opcional, ya incluido en Dockerfile)

```bash
python -m grpc_tools.protoc \
    -I proto \
    --python_out=app/infrastructure/grpc \
    --grpc_python_out=app/infrastructure/grpc \
    proto/auth.proto
```

---

## Pruebas unitarias

Ejecutar las pruebas dentro del contenedor:

```bash
docker exec -it auth-service pytest
```

Con verbose:

```bash
docker exec -it auth-service pytest -v
```

---

## Métodos gRPC

### Register
Crea un nuevo usuario.
```
Request:  { email, password }
Response: { user_id, created_at }
```

### Login
Autentica un usuario y devuelve un JWT almacenado en Redis.
```
Request:  { email, password }
Response: { access_token, expires_in }
```

### ValidateToken
Verifica que el token sea válido y esté activo en Redis.
```
Request:  { token }
Response: { is_valid, user_id }
```

### Logout
Invalida el token eliminándolo de Redis.
```
Request:  { token }
Response: { status }
```

---

## Arquitectura

```
/app
├── domain/
│   ├── entities/        # User entity
│   └── services/        # Validation domain service
├── application/
│   ├── usecases/        # Register, Login, ValidateToken, Logout
│   └── ports/           # Abstract interfaces (UserRepository, Cache, Security)
├── infrastructure/
│   ├── grpc/            # Proto stubs + gRPC servicer
│   ├── persistence/     # MongoDB adapter
│   ├── cache/           # Redis adapter
│   ├── security/        # bcrypt + JWT adapter
│   └── config/          # Environment config
└── main.py
```

---

## Probar el servicio con grpcurl

```bash
# Instalar grpcurl: https://github.com/fullstorydev/grpcurl

# Registrar usuario
grpcurl -plaintext -d '{"email":"user@test.com","password":"secret123"}' \
  localhost:50051 auth.AuthService/Register

# Login
grpcurl -plaintext -d '{"email":"user@test.com","password":"secret123"}' \
  localhost:50051 auth.AuthService/Login

# Validar token (reemplaza TOKEN con el access_token del Login)
grpcurl -plaintext -d '{"token":"TOKEN"}' \
  localhost:50051 auth.AuthService/ValidateToken

# Logout
grpcurl -plaintext -d '{"token":"TOKEN"}' \
  localhost:50051 auth.AuthService/Logout
```
