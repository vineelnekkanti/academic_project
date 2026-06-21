"""
Role-Based Access Control (RBAC)

Hierarchy: PLATFORM_ADMIN > PROFESSOR > TA > STUDENT

Course-scoped permissions are enforced via Enrollment records.
Platform-level permissions are enforced via the User.role field.
"""
import uuid
from functools import wraps
from typing import Callable

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User, UserRole
from app.models.course import Course, Enrollment, EnrollmentRole
from app.core.exceptions import ForbiddenError


# ── Role ordering for hierarchy checks ─────────────────────────────────────

ROLE_HIERARCHY = {
    UserRole.PLATFORM_ADMIN: 4,
    UserRole.PROFESSOR: 3,
    UserRole.TA: 2,
    UserRole.STUDENT: 1,
}


def role_gte(user_role: UserRole, minimum: UserRole) -> bool:
    return ROLE_HIERARCHY[user_role] >= ROLE_HIERARCHY[minimum]


# ── Course-scoped permission helpers ────────────────────────────────────────

async def get_course_enrollment(
    course_id: uuid.UUID,
    user: User,
    db: AsyncSession,
) -> Enrollment | None:
    result = await db.execute(
        select(Enrollment).where(
            Enrollment.course_id == course_id,
            Enrollment.user_id == user.id,
            Enrollment.is_active == True,
        )
    )
    return result.scalar_one_or_none()


async def assert_course_access(
    course_id: uuid.UUID,
    user: User,
    db: AsyncSession,
    minimum_role: EnrollmentRole | None = None,
) -> Course:
    """
    Raises ForbiddenError if:
    - Course does not exist or is soft-deleted
    - User is not enrolled or has insufficient course-level role
    (Platform admins bypass enrollment check)
    """
    course_result = await db.execute(
        select(Course).where(Course.id == course_id, Course.is_deleted == False)
    )
    course = course_result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Platform admins bypass course enrollment check
    if user.role == UserRole.PLATFORM_ADMIN:
        return course

    # Professors own their courses
    if user.role == UserRole.PROFESSOR and course.professor_id == user.id:
        return course

    # Enrolled users (TAs and students)
    enrollment = await get_course_enrollment(course_id, user, db)
    if not enrollment:
        raise ForbiddenError("You are not enrolled in this course")

    if minimum_role:
        enrollment_hierarchy = {EnrollmentRole.STUDENT: 1, EnrollmentRole.TA: 2}
        if enrollment_hierarchy[enrollment.role] < enrollment_hierarchy[minimum_role]:
            raise ForbiddenError("Insufficient course role")

    return course


# ── Platform-level permission assertions ────────────────────────────────────

def assert_platform_role(user: User, minimum: UserRole) -> None:
    if not role_gte(user.role, minimum):
        raise ForbiddenError(f"Requires {minimum} or higher platform role")


def require_platform_role(minimum: UserRole) -> Callable:
    """FastAPI dependency factory that asserts a minimum platform role."""
    from app.services.auth_service import get_current_verified_user
    def dependency(current_user: User = Depends(get_current_verified_user)) -> User:
        assert_platform_role(current_user, minimum)
        return current_user
    return dependency
