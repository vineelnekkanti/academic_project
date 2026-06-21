from fastapi import APIRouter, Depends, BackgroundTasks, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import UserRole
from app.models.audit import AuditAction
from app.schemas.auth import RegisterRequest, LoginRequest, RefreshRequest, TokenResponse, UserOut
from app.services.auth_service import (
    register_user, authenticate_user, create_tokens,
    refresh_tokens, verify_email, get_current_verified_user,
)
from app.services.audit_service import log_event
from app.services.notification_service import send_verification_email
from app.core.security import hash_ip

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", status_code=201)
async def register(
    body: RegisterRequest,
    background: BackgroundTasks,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    user = await register_user(
        email=body.email,
        name=body.name,
        password=body.password,
        zid=body.zid,
        role=UserRole.STUDENT,  # Default; admins promote via admin API
        db=db,
    )
    await log_event(
        db=db,
        action=AuditAction.USER_REGISTERED,
        resource_type="user",
        resource_id=str(user.id),
        ip=request.client.host if request.client else None,
    )
    background.add_task(
        send_verification_email, user.email, user.name, user.email_verification_token
    )
    return {"message": "Registration successful. Please check your email to verify your account."}


@router.get("/verify-email")
async def verify(token: str, db: AsyncSession = Depends(get_db)):
    user = await verify_email(token, db)
    await log_event(
        db=db, action=AuditAction.USER_EMAIL_VERIFIED,
        resource_type="user", resource_id=str(user.id),
    )
    return {"message": "Email verified. You can now log in."}


@router.post("/login", response_model=TokenResponse)
async def login(
    body: LoginRequest,
    request: Request,
    db: AsyncSession = Depends(get_db),
):
    user = await authenticate_user(body.email, body.password, db)
    tokens = await create_tokens(user, db)
    await log_event(
        db=db, action=AuditAction.USER_LOGIN,
        resource_type="user", resource_id=str(user.id),
        actor_id=user.id,
        ip=request.client.host if request.client else None,
    )
    return tokens


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    return await refresh_tokens(body.refresh_token, db)


@router.get("/me", response_model=UserOut)
async def me(current_user=Depends(get_current_verified_user)):
    return current_user
