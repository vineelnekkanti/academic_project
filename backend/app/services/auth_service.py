import uuid
from datetime import datetime, timezone

from fastapi import Depends
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import UnauthorizedError, ConflictError, ForbiddenError
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    hash_token,
    refresh_token_expiry,
    decode_access_token,
    create_verification_token,
)
from app.database import get_db
from app.models.user import User, UserRole, RefreshToken
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import Request

settings = get_settings()
bearer_scheme = HTTPBearer(auto_error=False)

MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


async def register_user(
    email: str,
    name: str,
    password: str,
    zid: str | None,
    role: UserRole,
    db: AsyncSession,
) -> User:
    existing = await db.execute(select(User).where(User.email == email.lower()))
    if existing.scalar_one_or_none():
        raise ConflictError("Email already registered")

    verification_token = create_verification_token()
    user = User(
        email=email.lower(),
        name=name,
        zid=zid,
        hashed_password=hash_password(password),
        role=role,
        email_verification_token=verification_token,
    )
    db.add(user)
    await db.flush()
    return user


async def verify_email(token: str, db: AsyncSession) -> User:
    result = await db.execute(
        select(User).where(User.email_verification_token == token, User.email_verified == False)
    )
    user = result.scalar_one_or_none()
    if not user:
        raise UnauthorizedError("Invalid or expired verification token")
    user.email_verified = True
    user.email_verification_token = None
    return user


async def authenticate_user(email: str, password: str, db: AsyncSession) -> User:
    result = await db.execute(select(User).where(User.email == email.lower(), User.is_active == True))
    user = result.scalar_one_or_none()

    if not user:
        raise UnauthorizedError("Invalid credentials")

    # Check lockout
    if user.locked_until and user.locked_until > datetime.now(timezone.utc):
        raise ForbiddenError(f"Account locked. Try again after {user.locked_until.isoformat()}")

    if not verify_password(password, user.hashed_password):
        user.failed_login_attempts += 1
        if user.failed_login_attempts >= MAX_LOGIN_ATTEMPTS:
            from datetime import timedelta
            user.locked_until = datetime.now(timezone.utc) + timedelta(minutes=LOCKOUT_MINUTES)
            user.failed_login_attempts = 0
        raise UnauthorizedError("Invalid credentials")

    # Reset on success
    user.failed_login_attempts = 0
    user.locked_until = None
    return user


async def create_tokens(user: User, db: AsyncSession) -> dict:
    access_token = create_access_token(
        subject=str(user.id),
        extra={
            "role": user.role.value if hasattr(user.role, "value") else str(user.role),
            "email": user.email,
        },
    )
    raw_refresh = create_refresh_token()
    token_hash = hash_token(raw_refresh)

    db.add(RefreshToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=refresh_token_expiry(),
    ))

    return {
        "access_token": access_token,
        "refresh_token": raw_refresh,
        "token_type": "bearer",
        "expires_in": settings.jwt_access_token_expire_minutes * 60,
    }


async def refresh_tokens(raw_refresh: str, db: AsyncSession) -> dict:
    token_hash = hash_token(raw_refresh)
    result = await db.execute(
        select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked == False,
        )
    )
    stored = result.scalar_one_or_none()
    if not stored or stored.expires_at < datetime.now(timezone.utc):
        raise UnauthorizedError("Invalid or expired refresh token")

    # Rotate: revoke old, issue new
    stored.revoked = True
    user_result = await db.execute(select(User).where(User.id == stored.user_id))
    user = user_result.scalar_one_or_none()
    if not user or not user.is_active:
        raise UnauthorizedError("User not found or inactive")

    return await create_tokens(user, db)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not credentials:
        raise UnauthorizedError("Missing authentication token")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = payload.get("sub")
    except (JWTError, Exception):
        raise UnauthorizedError("Invalid or expired token")

    result = await db.execute(select(User).where(User.id == uuid.UUID(user_id), User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        raise UnauthorizedError("User not found")
    return user


async def get_current_verified_user(user: User = Depends(get_current_user)) -> User:
    if not user.email_verified:
        raise ForbiddenError("Email not verified. Please check your inbox.")
    return user
