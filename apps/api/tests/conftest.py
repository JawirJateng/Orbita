from __future__ import annotations

from collections.abc import AsyncIterator, Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app import models  # noqa: F401
from app.core.config import Settings
from app.core.db import Base, make_engine
from app.main import create_app

ADMIN_EMAIL = "admin@orbita-demo.com"
ADMIN_PASSWORD = "OrbitaAdmin123"


@pytest.fixture()
def settings(tmp_path) -> Settings:
    return Settings(
        app_env="test",
        database_url=f"sqlite+aiosqlite:///{tmp_path / 'orbita-test.db'}",
        auto_create_tables=True,
        storage_local_path=str(tmp_path / "storage"),
        jwt_secret="test-secret-not-for-production-use",
        cookie_secure=False,
        tasks_eager=True,
        admin_email=ADMIN_EMAIL,
        admin_password=ADMIN_PASSWORD,
    )


@pytest.fixture()
def client(settings: Settings) -> Iterator[TestClient]:
    app = create_app(settings)
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
async def session_factory(settings: Settings) -> AsyncIterator[async_sessionmaker[AsyncSession]]:
    engine = make_engine(settings)
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    try:
        yield async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
    finally:
        await engine.dispose()


def register(client: TestClient, email: str = "user@orbita-demo.com") -> dict:
    response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "password": "OrbitaUser123", "full_name": "Test User"},
    )
    assert response.status_code == 201, response.text
    return response.json()


def login(client: TestClient, email: str, password: str) -> None:
    response = client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
