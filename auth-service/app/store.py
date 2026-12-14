from __future__ import annotations

import json
import os
import tempfile
import threading
from pathlib import Path
from typing import Any

from .security import hash_password

_lock = threading.RLock()


def database_path() -> Path:
    return Path(os.getenv("IMAGEFLOW_AUTH_DB", "./data/users.json"))


def load_users() -> dict[str, dict[str, str]]:
    path = database_path()
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        raise RuntimeError(f"No se pudo leer la base de usuarios: {path}")


def save_users(users: dict[str, dict[str, str]]) -> None:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix="users-", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as temp_file:
            json.dump(users, temp_file, ensure_ascii=False, indent=2)
            temp_file.flush()
            os.fsync(temp_file.fileno())
        os.chmod(temp_name, 0o600)
        os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def seed_user(username: str, password: str, role: str) -> None:
    if not username or not password:
        return
    if role not in {"user", "admin"}:
        raise ValueError("Rol inicial inválido")
    with _lock:
        users = load_users()
        if username not in users:
            users[username] = {"password_hash": hash_password(password), "role": role}
            save_users(users)


def get_user(username: str) -> dict[str, str] | None:
    with _lock:
        return load_users().get(username)
