import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.audit import AuditAction
from app.models.grade import Grade, GradeStatus, GradeOverride, Appeal, AppealStatus
from app.models.submission import Submission, SubmissionState
from app.models.user import User, UserRole
from app.schemas.grade import GradeOut, GradeOverrideRequest, AppealResolveRequest, AppealOut
from app.services.auth_service import get_current_verified_user
from app.services.audit_service import log_event
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError, NotFoundError, ValidationError

router = APIRouter(prefix="/grading", tags=["grading"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.get("/queue", response_model=list[GradeOut])
async def get_review_queue(
    course_id: uuid.UUID = Query(...),
    current_user: CurrentUser = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all grades in IN_REVIEW state for the given course (for HITL review)."""
    await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.TA, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors and TAs can access the grading queue")

    result = await db.execute(
        select(Grade)
        .join(Submission, Submission.id == Grade.submission_id)
        .where(Submission.course_id == course_id, Grade.status == GradeStatus.IN_REVIEW)
    )
    return result.scalars().all()


@router.post("/grades/{grade_id}/approve")
async def approve_grade(
    grade_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    grade = await _require_grade(grade_id, db)
    submission = await _require_submission(grade.submission_id, db)
    await assert_course_access(submission.course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.TA, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors and TAs can approve grades")

    grade.status = GradeStatus.APPROVED
    grade.reviewed_by_id = current_user.id
    submission.state = SubmissionState.GRADED
    await log_event(db, AuditAction.GRADE_APPROVED, "grade", str(grade_id), current_user.id, submission.course_id)
    return {"status": "approved"}


@router.post("/grades/{grade_id}/override")
async def override_grade(
    grade_id: uuid.UUID,
    body: GradeOverrideRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    grade = await _require_grade(grade_id, db)
    submission = await _require_submission(grade.submission_id, db)
    await assert_course_access(submission.course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can override grades")
    if not body.reason or not body.reason.strip():
        raise ValidationError("Override reason is required")

    old_score = grade.total_score
    grade.total_score = body.new_score
    grade.status = GradeStatus.OVERRIDDEN
    grade.reviewed_by_id = current_user.id

    db.add(GradeOverride(
        grade_id=grade_id,
        overridden_by_id=current_user.id,
        old_score=old_score,
        new_score=body.new_score,
        reason=body.reason,
    ))
    await log_event(
        db, AuditAction.GRADE_OVERRIDDEN, "grade", str(grade_id), current_user.id, submission.course_id,
        before_snapshot={"score": old_score},
        after_snapshot={"score": body.new_score, "reason": body.reason},
    )
    return {"status": "overridden", "new_score": body.new_score}


@router.post("/courses/{course_id}/assignments/{assignment_id}/release-grades")
async def release_grades(
    course_id: uuid.UUID,
    assignment_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Release all APPROVED grades for an assignment to students."""
    await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can release grades")

    result = await db.execute(
        select(Grade)
        .join(Submission, Submission.id == Grade.submission_id)
        .where(Submission.assignment_id == assignment_id, Grade.status == GradeStatus.APPROVED)
    )
    grades = result.scalars().all()
    for g in grades:
        g.status = GradeStatus.RELEASED
        sub = await _require_submission(g.submission_id, db)
        sub.state = SubmissionState.RELEASED

    await log_event(
        db, AuditAction.GRADES_RELEASED, "assignment", str(assignment_id),
        current_user.id, course_id,
        after_snapshot={"released_count": len(grades)},
    )
    return {"released": len(grades)}


@router.post("/grades/{grade_id}/appeal", status_code=201, response_model=AppealOut)
async def submit_appeal(
    grade_id: uuid.UUID,
    body: dict,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    grade = await _require_grade(grade_id, db)
    submission = await _require_submission(grade.submission_id, db)
    if submission.student_id != current_user.id:
        raise ForbiddenError("You can only appeal your own grades")
    if grade.status != GradeStatus.RELEASED:
        raise ForbiddenError("You can only appeal released grades")

    appeal = Appeal(
        grade_id=grade_id,
        student_id=current_user.id,
        reason=body.get("reason", ""),
        evidence_code=body.get("evidence_code"),
        status=AppealStatus.OPEN,
    )
    db.add(appeal)
    await log_event(db, AuditAction.APPEAL_SUBMITTED, "appeal", str(appeal.id), current_user.id, submission.course_id)
    return appeal


@router.post("/appeals/{appeal_id}/resolve", response_model=AppealOut)
async def resolve_appeal(
    appeal_id: uuid.UUID,
    body: AppealResolveRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    a_result = await db.execute(select(Appeal).where(Appeal.id == appeal_id))
    appeal = a_result.scalar_one_or_none()
    if not appeal:
        raise NotFoundError("Appeal not found")

    grade = await _require_grade(appeal.grade_id, db)
    submission = await _require_submission(grade.submission_id, db)
    await assert_course_access(submission.course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can resolve appeals")

    appeal.status = AppealStatus.RESOLVED
    appeal.resolved_by_id = current_user.id
    appeal.resolution_notes = body.resolution_notes

    if body.adjusted_score is not None:
        appeal.adjusted_score = body.adjusted_score
        grade.total_score = body.adjusted_score
        grade.status = GradeStatus.RELEASED

    await log_event(db, AuditAction.APPEAL_RESOLVED, "appeal", str(appeal_id), current_user.id, submission.course_id)
    return appeal


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _require_grade(grade_id: uuid.UUID, db: AsyncSession) -> Grade:
    result = await db.execute(select(Grade).where(Grade.id == grade_id))
    grade = result.scalar_one_or_none()
    if not grade:
        raise NotFoundError("Grade not found")
    return grade


async def _require_submission(submission_id: uuid.UUID, db: AsyncSession) -> Submission:
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    sub = result.scalar_one_or_none()
    if not sub:
        raise NotFoundError("Submission not found")
    return sub
