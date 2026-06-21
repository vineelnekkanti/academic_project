"""Unit tests for auth service."""
import pytest
from app.core.security import hash_password, verify_password, create_access_token, decode_access_token
from app.core.exceptions import UnauthorizedError


def test_password_round_trip():
    pw = "Sup3rS3cret!!"
    hashed = hash_password(pw)
    assert verify_password(pw, hashed)
    assert not verify_password("wrong", hashed)


def test_jwt_round_trip():
    token = create_access_token({"sub": "user-id-123"})
    payload = decode_access_token(token)
    assert payload["sub"] == "user-id-123"
    assert payload["type"] == "access"


def test_jwt_wrong_type_rejected():
    """A refresh token claim disguised as an access token must be rejected."""
    from jose import jwt as jose_jwt
    from app.config import get_settings
    settings = get_settings()
    bad_token = jose_jwt.encode(
        {"sub": "user-123", "type": "refresh"},
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    with pytest.raises(UnauthorizedError):
        decode_access_token(bad_token)


@pytest.mark.asyncio
async def test_register_and_login(client, db_session):
    """Integration: register, then login returns tokens."""
    reg_resp = await client.post("/api/v1/auth/register", json={
        "email": "test@example.com",
        "name": "Test User",
        "password": "ValidPass1!abc",
    })
    assert reg_resp.status_code == 201

    # Manually mark email verified since SMTP is not running in tests
    from sqlalchemy import select
    from app.models.user import User
    result = await db_session.execute(select(User).where(User.email == "test@example.com"))
    user = result.scalar_one()
    user.email_verified = True
    await db_session.commit()

    login_resp = await client.post("/api/v1/auth/login", json={
        "email": "test@example.com",
        "password": "ValidPass1!abc",
    })
    assert login_resp.status_code == 200
    data = login_resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
