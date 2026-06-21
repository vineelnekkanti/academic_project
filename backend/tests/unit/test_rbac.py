"""Unit tests for RBAC helpers."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from app.models.user import User, UserRole
from app.core.rbac import role_gte, assert_platform_role
from app.core.exceptions import ForbiddenError


def make_user(role: UserRole) -> User:
    u = User.__new__(User)
    u.role = role
    return u


def test_role_gte_ordering():
    assert role_gte(UserRole.PLATFORM_ADMIN, UserRole.PROFESSOR)
    assert role_gte(UserRole.PROFESSOR, UserRole.TA)
    assert role_gte(UserRole.TA, UserRole.STUDENT)
    assert not role_gte(UserRole.STUDENT, UserRole.TA)
    assert not role_gte(UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN)


def test_assert_platform_role_passes():
    user = make_user(UserRole.PROFESSOR)
    # Should not raise
    assert_platform_role(user, UserRole.PROFESSOR)
    assert_platform_role(user, UserRole.STUDENT)


def test_assert_platform_role_fails():
    user = make_user(UserRole.STUDENT)
    with pytest.raises(ForbiddenError):
        assert_platform_role(user, UserRole.PROFESSOR)
