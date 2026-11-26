from __future__ import annotations

import hashlib
import secrets
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from app.core.config import Settings
from app.core.errors import UnauthorizedError

password_hash = PasswordHash.recommended()
ACCESS_COOKIE = "orbita_access"
REFRESH_COOKIE = "orbita_refresh"
REFRESH_COOKIE_PATH = "/api/v1/auth"


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed: str) -> bool:
    try:
        return password_hash.verify(password, hashed)
    except Exception:
        return False


def validate_password_strength(password: str) -> None:
    from app.core.errors import AppError

    if len(password) < 10:
        raise AppError(422, "weak_password", "Password must be at least 10 characters")
    if len(password) > 128:
        raise AppError(422, "weak_password", "Password must be at most 128 characters")
    if password.lower() == password and password.upper() == password:
        raise AppError(422, "weak_password", "Password must mix letters and numbers")


def create_access_token(user_id: str, roles: list[str], settings: Settings) -> str:
    now = datetime.now(UTC)
    claims = {
        "sub": user_id,
        "roles": roles,
        "type": "access",
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.access_token_minutes)).timestamp()),
        "jti": secrets.token_urlsafe(12),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm="HS256")


def decode_access_token(token: str, settings: Settings) -> dict[str, Any]:
    try:
        claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Invalid or expired session") from exc
    if claims.get("type") != "access" or not claims.get("sub"):
        raise UnauthorizedError("Invalid session token")
    return claims


def new_refresh_token() -> tuple[str, str]:
    raw = secrets.token_urlsafe(48)
    return raw, hash_refresh_token(raw)


def hash_refresh_token(raw: str) -> str:
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()
