import json

import pytest
from fastapi.testclient import TestClient

from app.main import create_app, _attempts
from app.store import seed_user


@pytest.fixture()
def client(tmp_path, monkeypatch):
    _attempts.clear()
    monkeypatch.setenv("IMAGEFLOW_JWT_SECRET", "test-secret-for-imageflow-at-least-32-bytes")
    monkeypatch.setenv("IMAGEFLOW_AUTH_DB", str(tmp_path / "users.json"))
    seed_user("demo", "Demo-Password-2026!", "user")
    seed_user("admin", "Admin-Password-2026!", "admin")
    with TestClient(create_app()) as test_client:
        yield test_client


def test_valid_credentials_return_bearer_token(client):
    response = client.post("/auth/token", data={"username": "demo", "password": "Demo-Password-2026!"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] == 1800


def test_invalid_credentials_are_rejected(client):
    response = client.post("/auth/token", data={"username": "demo", "password": "wrong"})
    assert response.status_code == 401


def test_password_is_stored_as_argon2_hash(client, tmp_path):
    path = tmp_path / "users.json"
    stored = json.loads(path.read_text(encoding="utf-8"))
    assert stored["demo"]["password_hash"].startswith("$argon2id$")
    assert "Demo-Password-2026!" not in path.read_text(encoding="utf-8")


def test_token_can_be_used_to_read_authenticated_identity(client):
    token = client.post("/auth/token", data={"username": "demo", "password": "Demo-Password-2026!"}).json()["access_token"]
    response = client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json() == {"username": "demo", "role": "user"}


def test_missing_token_is_rejected_by_identity_endpoint(client):
    assert client.get("/auth/me").status_code == 401


def test_login_rate_limit_blocks_repeated_failures(client):
    for _ in range(5):
        response = client.post("/auth/token", data={"username": "demo", "password": "incorrecta"})
        assert response.status_code == 401
    blocked = client.post("/auth/token", data={"username": "demo", "password": "incorrecta"})
    assert blocked.status_code == 429
