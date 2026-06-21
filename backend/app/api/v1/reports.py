import csv
import io
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.grade import Grade, GradeStatus
from app.models.submission import Submission
from app.models.user import User, UserRole
from app.schemas.grade import GradeOut
from app.services.auth_service import get_current_verified_user
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError

router = APIRouter(prefix="/reports", tags=["reports"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.get("/courses/{course_id}/summary")
async def course_grade_summary(
    course_id: uuid.UUID,
    assignment_id: uuid.UUID | None = Query(None),
    current_user: CurrentUser = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """Return aggregate stats (mean, median, std-dev) for all released grades."""
    await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.TA, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors and TAs can view reports")

    query = (
        select(Grade)
        .join(Submission, Submission.id == Grade.submission_id)
        .where(Submission.course_id == course_id, Grade.status == GradeStatus.RELEASED)
    )
    if assignment_id:
        query = query.where(Submission.assignment_id == assignment_id)

    result = await db.execute(query)
    grades = result.scalars().all()

    if not grades:
        return {"count": 0, "mean": 0, "median": 0, "min": 0, "max": 0}

    scores = sorted([g.total_score for g in grades])
    n = len(scores)
    mean = sum(scores) / n
    median = scores[n // 2] if n % 2 else (scores[n // 2 - 1] + scores[n // 2]) / 2

    return {
        "count": n,
        "mean": round(mean, 2),
        "median": round(median, 2),
        "min": scores[0],
        "max": scores[-1],
    }


@router.get("/courses/{course_id}/grades.csv")
async def export_grades_csv(
    course_id: uuid.UUID,
    assignment_id: uuid.UUID | None = Query(None),
    current_user: CurrentUser = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """Export all released grades as a downloadable CSV."""
    await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can export grade data")

    query = (
        select(Grade, Submission)
        .join(Submission, Submission.id == Grade.submission_id)
        .where(Submission.course_id == course_id, Grade.status == GradeStatus.RELEASED)
    )
    if assignment_id:
        query = query.where(Submission.assignment_id == assignment_id)

    result = await db.execute(query)
    rows = result.all()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["submission_id", "student_id", "question_id", "total_score", "max_score", "confidence", "is_late", "graded_at"])
    for grade, submission in rows:
        writer.writerow([
            str(submission.id),
            str(submission.student_id),
            str(submission.question_id),
            grade.total_score,
            grade.max_score,
            round(grade.confidence, 3) if grade.confidence else "",
            submission.is_late,
            grade.created_at.isoformat() if grade.created_at else "",
        ])

    output.seek(0)
    return StreamingResponse(
        iter([output.read()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=grades_{course_id}.csv"},
    )
