from __future__ import annotations

import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from threading import Lock

import jwt
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from .security import create_access_token, jwt_secret_from_env, verify_password
from .store import get_user

MAX_LOGIN_ATTEMPTS = 5
LOGIN_WINDOW_SECONDS = 60
_attempts: dict[str, deque[float]] = defaultdict(deque)
_attempts_lock = Lock()


def _check_login_rate(ip: str) -> None:
    now = time.monotonic()
    with _attempts_lock:
        bucket = _attempts[ip]
        while bucket and now - bucket[0] > LOGIN_WINDOW_SECONDS:
            bucket.popleft()
        if len(bucket) >= MAX_LOGIN_ATTEMPTS:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Demasiados intentos. Espera antes de volver a intentar.",
            )


def _record_failed_login(ip: str) -> None:
    with _attempts_lock:
        _attempts[ip].append(time.monotonic())


def _clear_login_attempts(ip: str) -> None:
    with _attempts_lock:
        _attempts.pop(ip, None)


@asynccontextmanager
async def lifespan(_: FastAPI):
    jwt_secret_from_env()
    yield


def create_app() -> FastAPI:
    application = FastAPI(
        title="ImageFlow Auth Service",
        version="1.0.0",
        description="Autenticación, emisión de JWT y protección de credenciales para ImageFlow.",
        lifespan=lifespan,
    )

    @application.get("/health")
    async def health():
        return {"service": "ImageFlow Auth", "status": "ok"}

    @application.post("/auth/token")
    async def login(request: Request, form: OAuth2PasswordRequestForm = Depends()):
        ip = request.client.host if request.client else "unknown"
        _check_login_rate(ip)
        user = get_user(form.username)
        # Respuesta uniforme: no revela si el usuario existe.
        if not user or not verify_password(form.password, user["password_hash"]):
            _record_failed_login(ip)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Usuario o contraseña incorrectos",
                headers={"WWW-Authenticate": "Bearer"},
            )

        _clear_login_attempts(ip)
        token, expires_in = create_access_token(form.username, user["role"], jwt_secret_from_env())
        return {"access_token": token, "token_type": "bearer", "expires_in": expires_in}

    @application.get("/auth/me")
    async def me(request: Request):
        authorization = request.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            raise HTTPException(status_code=401, detail="Token requerido")
        try:
            from .security import decode_access_token
            claims = decode_access_token(authorization[7:], jwt_secret_from_env())
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Token inválido o expirado")
        return {"username": claims["sub"], "role": claims["role"]}

    return application


app = create_app()
