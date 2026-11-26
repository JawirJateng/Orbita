from __future__ import annotations

import logging
import time
from collections import defaultdict, deque
from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.deps import get_current_user, get_db, get_settings
from app.core.errors import AppError
from app.core.security import ACCESS_COOKIE, REFRESH_COOKIE
from app.domains.administration.audit import write_audit
from app.domains.identity.models import User
from app.domains.identity.schemas import (
    AuthResponse,
    ChangePasswordRequest,
    LoginRequest,
    MessageResponse,
    RegisterRequest,
    UserOut,
)
from app.domains.identity.service import (
    authenticate,
    change_password,
    clear_auth_cookies,
    create_user,
    issue_session,
    revoke_refresh_token,
    rotate_refresh_token,
)

router = APIRouter(prefix="/auth", tags=["auth"])
logger = logging.getLogger("orbita.auth")

_attempts: dict[str, deque[float]] = defaultdict(deque)
_RATE_WINDOW = 60.0
_RATE_MAX = 10


def _rate_limit(request: Request, action: str) -> None:
    key = f"{action}:{request.client.host if request.client else 'unknown'}"
    now = time.monotonic()
    bucket = _attempts[key]
    while bucket and now - bucket[0] > _RATE_WINDOW:
        bucket.popleft()
    if len(bucket) >= _RATE_MAX:
        raise AppError(429, "rate_limited", "Too many attempts. Try again in a minute.")
    bucket.append(now)


@router.post("/register", response_model=AuthResponse, status_code=201)
async def register(
    payload: RegisterRequest,
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthResponse:
    _rate_limit(request, "register")
    user = await create_user(session, payload.email, payload.password, payload.full_name)
    await issue_session(session, user, response, settings, request)
    await write_audit(session, user.id, "auth.register", "user", str(user.id), None, request)
    return AuthResponse(user=UserOut.from_user(user))


@router.post("/login", response_model=AuthResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthResponse:
    _rate_limit(request, "login")
    user = await authenticate(session, payload.email, payload.password)
    await issue_session(session, user, response, settings, request)
    await write_audit(session, user.id, "auth.login", "user", str(user.id), None, request)
    return AuthResponse(user=UserOut.from_user(user))


@router.post("/refresh", response_model=AuthResponse)
async def refresh(
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> AuthResponse:
    raw = request.cookies.get(REFRESH_COOKIE)
    if not raw:
        raise AppError(401, "unauthorized", "No refresh session")
    user = await rotate_refresh_token(session, raw, response, settings, request)
    return AuthResponse(user=UserOut.from_user(user))


@router.post("/logout", response_model=MessageResponse)
async def logout(
    request: Request,
    response: Response,
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> MessageResponse:
    await revoke_refresh_token(session, request.cookies.get(REFRESH_COOKIE))
    clear_auth_cookies(response, settings)
    return MessageResponse(message="Signed out")


@router.get("/me", response_model=UserOut)
async def me(user: Annotated[User, Depends(get_current_user)]) -> UserOut:
    return UserOut.from_user(user)


@router.patch("/password", response_model=MessageResponse)
async def update_password(
    payload: ChangePasswordRequest,
    request: Request,
    response: Response,
    user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_db)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> MessageResponse:
    await change_password(session, user, payload.current_password, payload.new_password)
    clear_auth_cookies(response, settings)
    await write_audit(
        session, user.id, "auth.password_changed", "user", str(user.id), None, request
    )
    return MessageResponse(message="Password updated. Please sign in again.")


@router.get("/session")
async def session_probe(request: Request) -> dict[str, bool]:
    # Lets the web app decide whether to attempt a refresh without exposing token contents.
    has_cookie = request.cookies.get(REFRESH_COOKIE) or request.cookies.get(ACCESS_COOKIE)
    return {"has_session": bool(has_cookie)}
