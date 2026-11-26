from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import Request, Response
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.errors import AppError, ConflictError, UnauthorizedError
from app.core.security import (
    ACCESS_COOKIE,
    REFRESH_COOKIE,
    REFRESH_COOKIE_PATH,
    create_access_token,
    hash_password,
    hash_refresh_token,
    new_refresh_token,
    validate_password_strength,
    verify_password,
)
from app.core.time import as_utc
from app.domains.identity.models import RefreshToken, Role, User


async def get_or_create_role(session: AsyncSession, name: str) -> Role:
    role = await session.scalar(select(Role).where(Role.name == name))
    if role is None:
        role = Role(name=name)
        session.add(role)
        await session.flush()
    return role


async def get_user_by_email(session: AsyncSession, email: str) -> User | None:
    return await session.scalar(select(User).where(User.email == email.lower().strip()))


async def create_user(
    session: AsyncSession, email: str, password: str, full_name: str
) -> User:
    validate_password_strength(password)
    normalized = email.lower().strip()
    if await get_user_by_email(session, normalized):
        raise ConflictError("An account with this email already exists")
    role = await get_or_create_role(session, "user")
    user = User(
        email=normalized,
        full_name=full_name.strip(),
        password_hash=hash_password(password),
        roles=[role],
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def authenticate(session: AsyncSession, email: str, password: str) -> User:
    user = await get_user_by_email(session, email)
    if user is None or not verify_password(password, user.password_hash):
        raise UnauthorizedError("Invalid email or password")
    if not user.is_active:
        raise UnauthorizedError("This account is disabled")
    return user


def set_auth_cookies(
    response: Response, access_token: str, refresh_token: str, settings: Settings
) -> None:
    response.set_cookie(
        ACCESS_COOKIE,
        access_token,
        max_age=settings.access_token_minutes * 60,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path="/",
        domain=settings.cookie_domain or None,
    )
    response.set_cookie(
        REFRESH_COOKIE,
        refresh_token,
        max_age=settings.refresh_token_days * 86400,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        path=REFRESH_COOKIE_PATH,
        domain=settings.cookie_domain or None,
    )


def clear_auth_cookies(response: Response, settings: Settings) -> None:
    for name, path in ((ACCESS_COOKIE, "/"), (REFRESH_COOKIE, REFRESH_COOKIE_PATH)):
        response.delete_cookie(
            name,
            path=path,
            domain=settings.cookie_domain or None,
            secure=settings.cookie_secure,
            httponly=True,
            samesite="lax",
        )


async def issue_session(
    session: AsyncSession,
    user: User,
    response: Response,
    settings: Settings,
    request: Request,
) -> None:
    raw_refresh, token_hash = new_refresh_token()
    session.add(
        RefreshToken(
            user_id=user.id,
            token_hash=token_hash,
            expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_days),
            user_agent=(request.headers.get("user-agent") or "")[:255] or None,
            ip_address=request.client.host if request.client else None,
        )
    )
    await session.commit()
    access = create_access_token(str(user.id), user.role_names, settings)
    set_auth_cookies(response, access, raw_refresh, settings)


async def rotate_refresh_token(
    session: AsyncSession, raw_refresh: str, response: Response, settings: Settings, request: Request
) -> User:
    token_hash = hash_refresh_token(raw_refresh)
    record = await session.scalar(
        select(RefreshToken).where(RefreshToken.token_hash == token_hash)
    )
    now = datetime.now(UTC)
    if record is None or record.revoked_at is not None or as_utc(record.expires_at) <= now:
        raise UnauthorizedError("Session expired, please sign in again")
    user = await session.get(User, record.user_id)
    if user is None or not user.is_active:
        raise UnauthorizedError("Account unavailable")
    record.revoked_at = now
    await session.commit()
    await issue_session(session, user, response, settings, request)
    return user


async def revoke_refresh_token(session: AsyncSession, raw_refresh: str | None) -> None:
    if not raw_refresh:
        return
    await session.execute(
        update(RefreshToken)
        .where(RefreshToken.token_hash == hash_refresh_token(raw_refresh))
        .values(revoked_at=datetime.now(UTC))
    )
    await session.commit()


async def revoke_all_sessions(session: AsyncSession, user_id: object) -> None:
    await session.execute(
        update(RefreshToken)
        .where(RefreshToken.user_id == user_id, RefreshToken.revoked_at.is_(None))
        .values(revoked_at=datetime.now(UTC))
    )
    await session.commit()


async def change_password(
    session: AsyncSession, user: User, current_password: str, new_password: str
) -> None:
    if not verify_password(current_password, user.password_hash):
        raise AppError(422, "invalid_password", "Current password is incorrect")
    validate_password_strength(new_password)
    if verify_password(new_password, user.password_hash):
        raise AppError(422, "invalid_password", "New password must differ from the current one")
    user.password_hash = hash_password(new_password)
    await session.commit()
    await revoke_all_sessions(session, user.id)
