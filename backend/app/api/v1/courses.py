import csv
import io
import secrets
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.audit import AuditAction
from app.models.course import Course, CourseStatus, Enrollment, EnrollmentRole
from app.models.user import User, UserRole
from app.schemas.course import CourseCreate, CourseUpdate, CourseOut, BulkEnrollRow
from app.services.auth_service import get_current_verified_user, register_user
from app.services.audit_service import log_event
from app.core.rbac import assert_course_access, assert_platform_role
from app.core.exceptions import ForbiddenError, ConflictError, NotFoundError

router = APIRouter(prefix="/courses", tags=["courses"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.post("", status_code=201, response_model=CourseOut)
async def create_course(
    body: CourseCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    assert_platform_role(current_user, UserRole.PROFESSOR)
    course = Course(
        professor_id=current_user.id,
        code=body.code,
        name=body.name,
        term=body.term,
        description=body.description,
        default_language=body.default_language,
        late_submission_policy=body.late_submission_policy,
        late_penalty_percent_per_day=body.late_penalty_percent_per_day,
        resubmission_policy=body.resubmission_policy,
        appeal_window_days=body.appeal_window_days,
        enroll_code=secrets.token_urlsafe(8),
    )
    db.add(course)
    await db.flush()
    await log_event(db, AuditAction.COURSE_CREATED, "course", str(course.id), current_user.id)
    return course


@router.get("", response_model=list[CourseOut])
async def list_courses(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    if current_user.role == UserRole.PLATFORM_ADMIN:
        result = await db.execute(select(Course).where(Course.is_deleted == False))
        return result.scalars().all()
    if current_user.role == UserRole.PROFESSOR:
        result = await db.execute(
            select(Course).where(Course.professor_id == current_user.id, Course.is_deleted == False)
        )
        return result.scalars().all()
    # Students and TAs: courses via enrollment
    result = await db.execute(
        select(Course)
        .join(Enrollment, Enrollment.course_id == Course.id)
        .where(
            Enrollment.user_id == current_user.id,
            Enrollment.is_active == True,
            Course.is_deleted == False,
        )
    )
    return result.scalars().all()


@router.get("/{course_id}", response_model=CourseOut)
async def get_course(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    course = await assert_course_access(course_id, current_user, db)
    return course


@router.patch("/{course_id}", response_model=CourseOut)
async def update_course(
    course_id: uuid.UUID,
    body: CourseUpdate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    course = await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PLATFORM_ADMIN, UserRole.PROFESSOR):
        raise ForbiddenError("Only professors can update course settings")
    if current_user.role == UserRole.PROFESSOR and course.professor_id != current_user.id:
        raise ForbiddenError("You do not own this course")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(course, field, value)
    return course


@router.post("/{course_id}/publish")
async def publish_course(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    course = await assert_course_access(course_id, current_user, db)
    if course.professor_id != current_user.id and current_user.role != UserRole.PLATFORM_ADMIN:
        raise ForbiddenError("Only the course owner can publish")
    course.status = CourseStatus.ACTIVE
    return {"status": "active"}


@router.post("/{course_id}/enroll/csv", status_code=201)
async def bulk_enroll_csv(
    course_id: uuid.UUID,
    file: UploadFile = File(...),
    current_user: CurrentUser = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    CSV format: email,name,zid,role
    Creates accounts for new users and enrolls them.
    """
    course = await assert_course_access(course_id, current_user, db)
    if current_user.role == UserRole.STUDENT:
        raise ForbiddenError("Students cannot enroll others")

    content = await file.read()
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig")))
    enrolled = 0
    errors = []

    for row in reader:
        try:
            data = BulkEnrollRow(**{k.strip().lower(): v.strip() for k, v in row.items()})
            # Find or create user
            user_result = await db.execute(select(User).where(User.email == data.email.lower()))
            user = user_result.scalar_one_or_none()
            if not user:
                import secrets as _secrets
                temp_password = _secrets.token_urlsafe(16) + "Aa1!"
                user = await register_user(data.email, data.name, temp_password, data.zid, UserRole.STUDENT, db)
                user.email_verified = True  # Auto-verify for bulk-enrolled students

            # Check existing enrollment
            enroll_result = await db.execute(
                select(Enrollment).where(Enrollment.course_id == course_id, Enrollment.user_id == user.id)
            )
            if enroll_result.scalar_one_or_none():
                continue  # Already enrolled; skip

            enroll_role = EnrollmentRole.TA if data.role.lower() == "ta" else EnrollmentRole.STUDENT
            db.add(Enrollment(course_id=course_id, user_id=user.id, role=enroll_role))
            enrolled += 1
        except Exception as exc:
            errors.append({"row": dict(row), "error": str(exc)})

    return {"enrolled": enrolled, "errors": errors}


@router.post("/enroll/{enroll_code}", status_code=201)
async def self_enroll(
    enroll_code: str,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Course).where(Course.enroll_code == enroll_code, Course.status == CourseStatus.ACTIVE, Course.is_deleted == False)
    )
    course = result.scalar_one_or_none()
    if not course:
        raise NotFoundError("Invalid enrollment code or course is not active")

    existing = await db.execute(
        select(Enrollment).where(Enrollment.course_id == course.id, Enrollment.user_id == current_user.id)
    )
    if existing.scalar_one_or_none():
        raise ConflictError("Already enrolled in this course")

    db.add(Enrollment(course_id=course.id, user_id=current_user.id, role=EnrollmentRole.STUDENT))
    return {"message": f"Successfully enrolled in {course.name}"}
