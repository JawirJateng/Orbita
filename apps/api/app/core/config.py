from __future__ import annotations

from functools import lru_cache

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_JWT_SECRET = "dev-only-insecure-secret-change-me"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore", case_sensitive=False
    )

    app_env: str = "development"
    app_name: str = "ORBITA API"
    debug: bool = False
    web_url: str = "http://localhost:3000"
    api_url: str = "http://localhost:8000"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    database_url: str = "sqlite+aiosqlite:///./var/orbita.db"
    auto_create_tables: bool = True

    jwt_secret: str = DEFAULT_JWT_SECRET
    access_token_minutes: int = 30
    refresh_token_days: int = 7
    cookie_secure: bool = False
    cookie_domain: str | None = None

    admin_email: str | None = None
    admin_password: str | None = None

    providers_enabled: str = (
        "earth_search,copernicus,planetary_computer,openaerialmap,nasa_gibs"
    )
    provider_timeout_seconds: float = 20.0
    provider_max_retries: int = 2

    search_max_limit: int = 50
    search_max_range_days: int = 730
    max_aoi_area_km2: float = 5_000_000
    max_aoi_vertices: int = 5000

    storage_backend: str = "local"
    storage_local_path: str = "./var/storage"
    storage_bucket: str = "orbita"
    storage_endpoint: str = ""
    storage_access_key: str = ""
    storage_secret_key: str = ""
    storage_region: str = "us-east-1"
    # Optional browser-reachable S3 base (e.g. http://localhost:9000) for presigned URLs.
    storage_public_endpoint: str = ""
    signed_url_ttl_seconds: int = 900

    download_max_bytes: int = 500 * 1024 * 1024
    download_daily_limit: int = 20
    download_retention_days: int = 7
    active_job_limit: int = 3
    max_clip_pixels: int = 50_000_000
    analysis_max_pixels: int = 4_000_000
    analysis_daily_limit: int = 20
    analysis_output_dir: str = "./var/analysis"

    tasks_eager: bool = True
    redis_url: str = "redis://localhost:6379/0"
    log_level: str = "INFO"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def enabled_provider_ids(self) -> list[str]:
        return [item.strip() for item in self.providers_enabled.split(",") if item.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @model_validator(mode="after")
    def _guard_production_secrets(self) -> Settings:
        if self.is_production and self.jwt_secret == DEFAULT_JWT_SECRET:
            raise ValueError("JWT_SECRET must be set to a strong random value in production")
        if self.is_production and not self.cookie_secure:
            raise ValueError("COOKIE_SECURE must be true in production")
        if self.is_production and self.storage_backend == "local":
            raise ValueError("STORAGE_BACKEND must be s3 in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()
