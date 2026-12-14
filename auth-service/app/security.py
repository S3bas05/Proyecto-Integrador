from __future__ import annotations

import os
import time
from dataclasses import dataclass
from typing import Any

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError, VerifyMismatchError

ALGORITHM = "HS256"
ISSUER = "imageflow-auth"
TOKEN_MINUTES = 30
_password_hasher = PasswordHasher(time_cost=3, memory_cost=65536, parallelism=2)


def hash_password(password: str) -> str:
    """Devuelve un hash Argon2id; nunca cifra la contraseña de forma reversible."""
    return _password_hasher.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    try:
        return _password_hasher.verify(password_hash, plain_password)
    except (VerifyMismatchError, VerificationError, InvalidHashError):
        return False


def create_access_token(username: str, role: str, secret: str) -> tuple[str, int]:
    now = int(time.time())
    expires_in = TOKEN_MINUTES * 60
    payload = {
        "sub": username,
        "role": role,
        "iss": ISSUER,
        "iat": now,
        "exp": now + expires_in,
    }
    return jwt.encode(payload, secret, algorithm=ALGORITHM), expires_in


def decode_access_token(token: str, secret: str) -> dict[str, Any]:
    return jwt.decode(
        token,
        secret,
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        options={"require": ["sub", "role", "iss", "iat", "exp"]},
    )


def jwt_secret_from_env() -> str:
    secret = os.getenv("IMAGEFLOW_JWT_SECRET", "")
    if len(secret.encode("utf-8")) < 32:
        raise RuntimeError("IMAGEFLOW_JWT_SECRET debe tener al menos 32 bytes")
    return secret
