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
from app.schemas.grade import GradeOut, GradeOverrideRequest, AppealRequest, AppealResolveRequest, AppealOut
from app.services.auth_service import get_current_verified_user
from app.services.audit_service import log_event
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError, NotFoundError, ValidationError

router = APIRouter(prefix="/grading", tags=["grading"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.get("/queue", response_model=list[GradeOut])
async def get_review_queue(
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
    course_id: uuid.UUID = Query(...),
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

    db.add(GradeOverride(
        grade_id=grade_id,
        actor_id=current_user.id,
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
        db, AuditAction.GRADE_RELEASED, "assignment", str(assignment_id),
        current_user.id, course_id,
        after_snapshot={"released_count": len(grades)},
    )

    # Fire-and-forget grade release emails
    from app.services.notification_service import send_grade_release_email
    from sqlalchemy.orm import selectinload
    from app.models.course import Course
    from app.models.assignment import Assignment
    c_result = await db.execute(select(Course).where(Course.id == course_id))
    course_obj = c_result.scalar_one_or_none()
    a_result = await db.execute(select(Assignment).where(Assignment.id == assignment_id))
    assignment_obj = a_result.scalar_one_or_none()
    if course_obj and assignment_obj:
        from app.models.user import User as UserModel
        for g in grades:
            sub = await _require_submission(g.submission_id, db)
            u_result = await db.execute(select(UserModel).where(UserModel.id == sub.student_id))
            student = u_result.scalar_one_or_none()
            if student:
                import asyncio
                asyncio.create_task(send_grade_release_email(
                    student.email, student.name, course_obj.name, assignment_obj.title
                ))

    return {"released": len(grades)}


@router.post("/grades/{grade_id}/appeal", status_code=201, response_model=AppealOut)
async def submit_appeal(
    grade_id: uuid.UUID,
    body: AppealRequest,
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
        reason=body.reason,
        evidence_code=body.evidence_code,
        status=AppealStatus.SUBMITTED,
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

    appeal.status = AppealStatus(body.status)
    appeal.reviewer_id = current_user.id
    appeal.resolution_note = body.resolution_note
    from datetime import datetime, timezone
    appeal.resolved_at = datetime.now(timezone.utc)

    if body.adjusted_score is not None:
        appeal.adjusted_score = body.adjusted_score
        grade.total_score = body.adjusted_score
        grade.status = GradeStatus.RELEASED

    await log_event(db, AuditAction.APPEAL_RESOLVED, "appeal", str(appeal_id), current_user.id, submission.course_id)
    return appeal


@router.get("/submissions/{submission_id}/grade")
async def get_submission_grade(
    submission_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Return grade for a submission. Students can only see their own once approved/released."""
    submission = await _require_submission(submission_id, db)
    if submission.student_id != current_user.id:
        await assert_course_access(submission.course_id, current_user, db)

    result = await db.execute(select(Grade).where(Grade.submission_id == submission_id))
    grade = result.scalar_one_or_none()
    if not grade:
        raise NotFoundError("Grade not yet available")
    if current_user.role == UserRole.STUDENT and grade.status not in (GradeStatus.RELEASED, GradeStatus.APPROVED):
        raise NotFoundError("Grade not yet released")

    from app.models.grade import Feedback
    fb_result = await db.execute(select(Feedback).where(Feedback.grade_id == grade.id))
    feedback = fb_result.scalar_one_or_none()

    return {
        "id": str(grade.id),
        "submission_id": str(grade.submission_id),
        "total_score": grade.total_score,
        "max_score": grade.max_score,
        "confidence": grade.confidence,
        "status": grade.status,
        "ai_rationale": grade.ai_rationale,
        "test_results": grade.test_results,
        "graded_at": grade.graded_at,
        "feedback": feedback.auto_feedback if feedback else None,
        "manual_comment": feedback.manual_comment if feedback else None,
    }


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
