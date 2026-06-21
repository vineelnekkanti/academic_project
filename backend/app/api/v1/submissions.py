import uuid
import random
from datetime import datetime, timezone, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.assignment import Assignment, Exam, Question, TestCase
from app.models.audit import AuditAction
from app.models.submission import Submission, SubmissionState, ExamSession
from app.models.user import User, UserRole
from app.schemas.submission import SubmitCodeRequest, RunCodeRequest, RunCodeResponse, SubmissionOut, ExamSessionOut
from app.services.auth_service import get_current_verified_user
from app.services.audit_service import log_event
from app.services.code_runner import run_code, run_test_cases
from app.services.grading.orchestrator import grade_submission
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError, NotFoundError, ConflictError

router = APIRouter(tags=["submissions"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.post("/questions/{question_id}/run", response_model=RunCodeResponse)
async def run_code_preview(
    question_id: uuid.UUID,
    body: RunCodeRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Practice run: execute code and return results without saving a submission."""
    q_result = await db.execute(select(Question).where(Question.id == question_id))
    question = q_result.scalar_one_or_none()
    if not question:
        raise NotFoundError("Question not found")

    result = await run_code(body.code, body.language)
    # Run visible test cases for practice feedback
    tc_result = await db.execute(
        select(TestCase).where(
            TestCase.question_id == question_id,
            TestCase.is_hidden == False,
        ).order_by(TestCase.order_index)
    )
    visible_cases = [
        {
            "id": str(tc.id),
            "input_data": tc.input_data,
            "expected_output": tc.expected_output,
            "points": tc.points,
            "is_hidden": tc.is_hidden,
        }
        for tc in tc_result.scalars().all()
    ]
    visible_results = await run_test_cases(body.code, body.language, visible_cases)
    return RunCodeResponse(
        output=result.get("stdout"),
        error=result.get("stderr"),
        test_results=visible_results,
        execution_time_ms=result.get("duration_ms", 0),
    )


@router.post("/questions/{question_id}/submit", status_code=201, response_model=SubmissionOut)
async def submit_code(
    question_id: uuid.UUID,
    body: SubmitCodeRequest,
    background: BackgroundTasks,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """Submit code for grading (homework or exam)."""
    q_result = await db.execute(select(Question).where(Question.id == question_id))
    question = q_result.scalar_one_or_none()
    if not question:
        raise NotFoundError("Question not found")

    # Determine context (assignment or exam)
    assignment = None
    exam = None
    course_id = None

    if question.assignment_id:
        a_result = await db.execute(select(Assignment).where(Assignment.id == question.assignment_id))
        assignment = a_result.scalar_one_or_none()
        course_id = assignment.course_id if assignment else None
    elif question.exam_id:
        e_result = await db.execute(select(Exam).where(Exam.id == question.exam_id))
        exam = e_result.scalar_one_or_none()
        course_id = exam.course_id if exam else None

    if not course_id:
        raise NotFoundError("Associated course not found")

    await assert_course_access(course_id, current_user, db)

    # ── Exam-specific validations ─────────────────────────────────────────
    if exam:
        now = datetime.now(timezone.utc)
        if exam.starts_at and now < exam.starts_at:
            raise ForbiddenError("Exam has not started yet")
        if exam.ends_at and now > exam.ends_at:
            raise ForbiddenError("Exam has ended")

        # Verify active exam session
        session_result = await db.execute(
            select(ExamSession).where(
                ExamSession.exam_id == exam.id,
                ExamSession.student_id == current_user.id,
                ExamSession.submitted_at == None,
            )
        )
        session = session_result.scalar_one_or_none()
        if not session:
            raise ForbiddenError("No active exam session found. Start the exam first.")
        if now > session.expires_at:
            raise ForbiddenError("Your exam session has expired")

    # ── Check submission attempts ─────────────────────────────────────────
    existing_count_result = await db.execute(
        select(Submission).where(
            Submission.question_id == question_id,
            Submission.student_id == current_user.id,
        )
    )
    attempts_so_far = len(existing_count_result.scalars().all())

    max_attempts = assignment.max_attempts if assignment else 1
    if attempts_so_far >= max_attempts:
        raise ConflictError(f"Maximum attempts ({max_attempts}) reached for this question")

    # ── Deadline and late check ────────────────────────────────────────────
    is_late = False
    if assignment and assignment.due_at:
        now = datetime.now(timezone.utc)
        if now > assignment.due_at:
            from app.models.course import Course
            c_result = await db.execute(select(Course).where(Course.id == assignment.course_id))
            course_obj = c_result.scalar_one_or_none()
            if course_obj and course_obj.late_submission_policy == "reject":
                raise ForbiddenError("Submission deadline has passed")
            is_late = True

    # ── Execute code and capture output ───────────────────────────────────
    exec_result = await run_code(body.code, body.language)

    submission = Submission(
        question_id=question_id,
        student_id=current_user.id,
        course_id=course_id,
        assignment_id=question.assignment_id,
        exam_id=question.exam_id,
        code=body.code,
        language=body.language,
        attempt_number=attempts_so_far + 1,
        state=SubmissionState.SUBMITTED,
        execution_output=exec_result.get("stdout"),
        execution_error=exec_result.get("stderr"),
        execution_time_ms=exec_result.get("duration_ms"),
        is_late=is_late,
    )
    db.add(submission)
    await db.flush()

    await log_event(
        db, AuditAction.SUBMISSION_RECEIVED, "submission",
        str(submission.id), current_user.id, course_id,
    )

    # Trigger async grading
    background.add_task(_grade_async, submission.id)
    return submission


async def _grade_async(submission_id: uuid.UUID):
    """Background task to run grading pipeline."""
    from app.database import AsyncSessionLocal
    async with AsyncSessionLocal() as db:
        try:
            await grade_submission(submission_id, db)
            await db.commit()
        except Exception as exc:
            import logging
            logging.getLogger("academicode").error("Grading failed for %s: %s", submission_id, exc)


@router.get("/questions/{question_id}/my-submissions", response_model=list[SubmissionOut])
async def list_my_submissions_for_question(
    question_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Submission)
        .where(Submission.question_id == question_id, Submission.student_id == current_user.id)
        .order_by(Submission.submitted_at.desc())
    )
    return result.scalars().all()


@router.get("/assignments/{assignment_id}/my-submissions")
async def list_my_submissions_for_assignment(
    assignment_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    q_result = await db.execute(
        select(Question).where(Question.assignment_id == assignment_id).order_by(Question.order_index)
    )
    questions = q_result.scalars().all()
    question_ids = [q.id for q in questions]

    sub_result = await db.execute(
        select(Submission)
        .where(Submission.student_id == current_user.id, Submission.question_id.in_(question_ids))
        .order_by(Submission.submitted_at.desc())
    )
    submissions = sub_result.scalars().all()

    latest_by_question: dict = {}
    for s in submissions:
        qid = str(s.question_id)
        if qid not in latest_by_question:
            latest_by_question[qid] = s

    return [
        {
            "question_id": str(qid),
            "submission_id": str(s.id),
            "state": s.state,
            "submitted_at": s.submitted_at,
            "attempt_number": s.attempt_number,
        }
        for qid, s in latest_by_question.items()
    ]


@router.get("/submissions/{submission_id}", response_model=SubmissionOut)
async def get_submission(
    submission_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = result.scalar_one_or_none()
    if not submission:
        raise NotFoundError("Submission not found")
    if submission.student_id != current_user.id and current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN, UserRole.TA):
        raise ForbiddenError("You cannot view this submission")
    return submission


# ── Exam session management ───────────────────────────────────────────────────

@router.post("/exams/{exam_id}/start-session", status_code=201, response_model=ExamSessionOut)
async def start_exam_session(
    exam_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    e_result = await db.execute(select(Exam).where(Exam.id == exam_id))
    exam = e_result.scalar_one_or_none()
    if not exam:
        raise NotFoundError("Exam not found")

    now = datetime.now(timezone.utc)
    if exam.starts_at and now < exam.starts_at:
        raise ForbiddenError("Exam has not started yet")
    if exam.ends_at and now > exam.ends_at:
        raise ForbiddenError("Exam has ended")

    # Check no existing session
    existing = await db.execute(
        select(ExamSession).where(ExamSession.exam_id == exam_id, ExamSession.student_id == current_user.id)
    )
    if existing.scalar_one_or_none():
        raise ConflictError("Exam session already started")

    # Randomize question order if enabled
    q_result = await db.execute(select(Question).where(Question.exam_id == exam_id))
    questions = q_result.scalars().all()
    q_ids = [str(q.id) for q in questions]
    if exam.randomize_questions:
        random.shuffle(q_ids)

    expires_at = now + timedelta(minutes=exam.duration_minutes)
    session = ExamSession(
        exam_id=exam_id,
        student_id=current_user.id,
        started_at=now,
        expires_at=expires_at,
        question_order=q_ids,
    )
    db.add(session)
    return session


