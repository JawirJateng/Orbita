from __future__ import annotations

from fastapi.testclient import TestClient

from tests.conftest import login, register

SQUARE = {
    "type": "Polygon",
    "coordinates": [[[10.0, 45.0], [10.1, 45.0], [10.1, 45.1], [10.0, 45.1], [10.0, 45.0]]],
}


def test_aoi_crud_and_validation(client: TestClient) -> None:
    register(client)
    created = client.post("/api/v1/aois", json={"name": "Po Valley", "geometry": SQUARE})
    assert created.status_code == 201, created.text
    aoi = created.json()
    assert aoi["name"] == "Po Valley"
    assert aoi["area_km2"] > 0
    assert len(aoi["bbox"]) == 4

    listed = client.get("/api/v1/aois")
    assert listed.status_code == 200
    assert len(listed.json()) == 1

    updated = client.patch(f"/api/v1/aois/{aoi['id']}", json={"name": "Renamed"})
    assert updated.status_code == 200
    assert updated.json()["name"] == "Renamed"

    assert client.delete(f"/api/v1/aois/{aoi['id']}").status_code == 204
    assert client.get(f"/api/v1/aois/{aoi['id']}").status_code == 404


def test_invalid_geometry_rejected(client: TestClient) -> None:
    register(client)
    line = {"type": "LineString", "coordinates": [[10.0, 45.0], [10.1, 45.1]]}
    response = client.post("/api/v1/aois", json={"name": "Line", "geometry": line})
    assert response.status_code == 422
    assert response.json()["code"] == "invalid_geometry"


def test_aoi_ownership_isolation(client: TestClient) -> None:
    register(client, "owner@orbita-demo.com")
    created = client.post("/api/v1/aois", json={"name": "Private", "geometry": SQUARE})
    aoi_id = created.json()["id"]
    client.post("/api/v1/auth/logout")

    register(client, "intruder@orbita-demo.com")
    assert client.get(f"/api/v1/aois/{aoi_id}").status_code == 404
    assert client.delete(f"/api/v1/aois/{aoi_id}").status_code == 404


def test_admin_self_lockout_guard(client: TestClient) -> None:
    login(client, "admin@orbita-demo.com", "OrbitaAdmin123")
    me = client.get("/api/v1/auth/me").json()
    response = client.patch(
        f"/api/v1/admin/users/{me['id']}", json={"roles": ["user"]}
    )
    assert response.status_code == 409
    assert response.json()["code"] == "self_lockout"
