from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import login, register


def test_register_login_me_logout(client: TestClient) -> None:
    payload = register(client)
    assert payload["user"]["email"] == "user@orbita-demo.com"
    assert payload["user"]["roles"] == ["user"]

    me = client.get("/api/v1/auth/me")
    assert me.status_code == 200
    assert me.json()["email"] == "user@orbita-demo.com"

    client.post("/api/v1/auth/logout")
    assert client.get("/api/v1/auth/me").status_code == 401


def test_duplicate_email_rejected(client: TestClient) -> None:
    register(client)
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "user@orbita-demo.com", "password": "OrbitaUser123", "full_name": "Again"},
    )
    assert response.status_code == 409
    assert response.json()["code"] == "conflict"


def test_weak_password_rejected(client: TestClient) -> None:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "weak@orbita-demo.com", "password": "short", "full_name": "Weak"},
    )
    assert response.status_code == 422
    assert response.json()["code"] in {"weak_password", "validation_error"}


def test_login_wrong_password(client: TestClient) -> None:
    register(client)
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "user@orbita-demo.com", "password": "WrongPassword123"},
    )
    assert response.status_code == 401


def test_refresh_rotates_session(client: TestClient) -> None:
    register(client)
    old_refresh = client.cookies.get("orbita_refresh")
    refreshed = client.post("/api/v1/auth/refresh")
    assert refreshed.status_code == 200
    new_refresh = client.cookies.get("orbita_refresh")
    assert new_refresh and new_refresh != old_refresh

    replay = client.post("/api/v1/auth/refresh", cookies={"orbita_refresh": old_refresh})
    assert replay.status_code == 401


def test_admin_rbac(client: TestClient) -> None:
    register(client)
    assert client.get("/api/v1/admin/overview").status_code == 403

    client.post("/api/v1/auth/logout")
    login(client, "admin@orbita-demo.com", "OrbitaAdmin123")
    overview = client.get("/api/v1/admin/overview")
    assert overview.status_code == 200
    assert overview.json()["counts"]["providers_configured"] >= 5
