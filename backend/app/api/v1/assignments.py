import uuid
from typing import Annotated
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.assignment import Assignment, Exam, Question, TestCase, Rubric, RubricCriterion, AssignmentStatus
from app.models.audit import AuditAction
from app.models.user import User, UserRole
from app.schemas.assignment import AssignmentCreate, AssignmentOut, ExamCreate, ExamOut
from app.services.auth_service import get_current_verified_user
from app.services.audit_service import log_event
from app.core.rbac import assert_course_access
from app.core.exceptions import ForbiddenError, NotFoundError


class QuestionCreateBody(BaseModel):
    title: str
    body: str
    question_type: str = "code"
    language: str = "python"
    starter_code: str | None = None
    points: float = 10.0

router = APIRouter(tags=["assignments"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


# ── Assignments ──────────────────────────────────────────────────────────────

@router.post("/courses/{course_id}/assignments", status_code=201, response_model=AssignmentOut)
async def create_assignment(
    course_id: uuid.UUID,
    body: AssignmentCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    course = await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can create assignments")

    total_points = sum(q.points for q in body.questions)
    assignment = Assignment(
        course_id=course_id,
        title=body.title,
        description=body.description,
        available_at=body.available_at,
        due_at=body.due_at,
        max_attempts=body.max_attempts,
        total_points=total_points,
        grading_confidence_threshold=body.grading_confidence_threshold,
    )
    db.add(assignment)
    await db.flush()

    _add_questions(assignment.id, None, body.questions, db)
    if body.rubric:
        _add_rubric(assignment.id, None, body.rubric, db)

    await log_event(db, AuditAction.COURSE_UPDATED, "assignment", str(assignment.id), current_user.id, course_id)
    return assignment


@router.get("/courses/{course_id}/assignments", response_model=list[AssignmentOut])
async def list_assignments(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await assert_course_access(course_id, current_user, db)
    result = await db.execute(
        select(Assignment).where(Assignment.course_id == course_id, Assignment.is_deleted == False)
    )
    return result.scalars().all()


@router.get("/assignments/{assignment_id}")
async def get_assignment(
    assignment_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id, Assignment.is_deleted == False))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise NotFoundError("Assignment not found")

    await assert_course_access(assignment.course_id, current_user, db)

    q_result = await db.execute(
        select(Question).where(Question.assignment_id == assignment_id).order_by(Question.order_index)
    )
    questions = []
    for question in q_result.scalars().all():
        tc_result = await db.execute(
            select(TestCase).where(TestCase.question_id == question.id).order_by(TestCase.order_index)
        )
        questions.append({
            "id": str(question.id),
            "title": question.title,
            "body": question.body,
            "question_type": question.question_type,
            "language": question.language,
            "starter_code": question.starter_code,
            "points": question.points,
            "order_index": question.order_index,
            "options": question.options,
            "correct_answer": question.correct_answer,
            "test_cases": [
                {
                    "id": str(tc.id),
                    "description": tc.description,
                    "input_data": tc.input_data,
                    "expected_output": tc.expected_output,
                    "is_hidden": tc.is_hidden,
                    "points": tc.points,
                    "order_index": tc.order_index,
                }
                for tc in tc_result.scalars().all()
            ],
        })

    rubric_result = await db.execute(select(Rubric).where(Rubric.assignment_id == assignment_id))
    rubric = rubric_result.scalar_one_or_none()
    rubric_payload = None
    if rubric:
        crit_result = await db.execute(
            select(RubricCriterion).where(RubricCriterion.rubric_id == rubric.id).order_by(RubricCriterion.order_index)
        )
        rubric_payload = {
            "id": str(rubric.id),
            "description": rubric.description,
            "deterministic_weight": rubric.deterministic_weight,
            "ai_weight": rubric.ai_weight,
            "criteria": [
                {
                    "id": str(c.id),
                    "name": c.name,
                    "description": c.description,
                    "max_points": c.max_points,
                    "ai_hint": c.ai_hint,
                    "order_index": c.order_index,
                }
                for c in crit_result.scalars().all()
            ],
        }

    return {
        "id": str(assignment.id),
        "course_id": str(assignment.course_id),
        "title": assignment.title,
        "description": assignment.description,
        "status": assignment.status,
        "available_at": assignment.available_at,
        "due_at": assignment.due_at,
        "max_attempts": assignment.max_attempts,
        "total_points": assignment.total_points,
        "grading_confidence_threshold": assignment.grading_confidence_threshold,
        "created_at": assignment.created_at,
        "questions": questions,
        "rubric": rubric_payload,
    }


@router.post("/assignments/{assignment_id}/questions", status_code=201)
async def add_question(
    assignment_id: uuid.UUID,
    body: "QuestionCreateBody",
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id, Assignment.is_deleted == False))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise NotFoundError("Assignment not found")
    await assert_course_access(assignment.course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can add questions")

    order_result = await db.execute(select(Question).where(Question.assignment_id == assignment_id))
    existing = order_result.scalars().all()
    order_index = len(existing)

    question = Question(
        assignment_id=assignment_id,
        title=body.title,
        body=body.body,
        question_type=body.question_type,
        language=body.language,
        starter_code=body.starter_code,
        points=body.points,
        order_index=order_index,
    )
    db.add(question)
    await db.flush()

    # Update assignment total_points
    assignment.total_points = sum(q.points for q in existing) + body.points

    return {
        "id": str(question.id),
        "title": question.title,
        "body": question.body,
        "question_type": question.question_type,
        "language": question.language,
        "starter_code": question.starter_code,
        "points": question.points,
        "order_index": question.order_index,
    }


@router.post("/courses/{course_id}/assignments/{assignment_id}/publish")
async def publish_assignment(
    course_id: uuid.UUID,
    assignment_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can publish assignments")
    result = await db.execute(select(Assignment).where(Assignment.id == assignment_id, Assignment.course_id == course_id))
    assignment = result.scalar_one_or_none()
    if not assignment:
        raise NotFoundError("Assignment not found")
    assignment.status = AssignmentStatus.PUBLISHED
    return {"status": "published"}


# ── Exams ────────────────────────────────────────────────────────────────────

@router.post("/courses/{course_id}/exams", status_code=201, response_model=ExamOut)
async def create_exam(
    course_id: uuid.UUID,
    body: ExamCreate,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    course = await assert_course_access(course_id, current_user, db)
    if current_user.role not in (UserRole.PROFESSOR, UserRole.PLATFORM_ADMIN):
        raise ForbiddenError("Only professors can create exams")

    total_points = sum(q.points for q in body.questions)
    exam = Exam(
        course_id=course_id,
        title=body.title,
        description=body.description,
        starts_at=body.starts_at,
        ends_at=body.ends_at,
        duration_minutes=body.duration_minutes,
        total_points=total_points,
        randomize_questions=body.randomize_questions,
        grading_confidence_threshold=body.grading_confidence_threshold,
        # These are hardcoded for exam safety
        show_hints=False,
        ai_tutor_enabled=False,
        auto_submit_on_expiry=True,
    )
    db.add(exam)
    await db.flush()

    _add_questions(None, exam.id, body.questions, db)
    if body.rubric:
        _add_rubric(None, exam.id, body.rubric, db)

    await log_event(db, AuditAction.EXAM_PUBLISHED, "exam", str(exam.id), current_user.id, course_id)
    return exam


@router.get("/courses/{course_id}/exams", response_model=list[ExamOut])
async def list_exams(
    course_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    await assert_course_access(course_id, current_user, db)
    result = await db.execute(
        select(Exam).where(Exam.course_id == course_id, Exam.is_deleted == False)
    )
    return result.scalars().all()


@router.get("/exams/{exam_id}")
async def get_exam(
    exam_id: uuid.UUID,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Exam).where(Exam.id == exam_id, Exam.is_deleted == False))
    exam = result.scalar_one_or_none()
    if not exam:
        raise NotFoundError("Exam not found")

    await assert_course_access(exam.course_id, current_user, db)

    q_result = await db.execute(
        select(Question).where(Question.exam_id == exam_id).order_by(Question.order_index)
    )
    questions = []
    for question in q_result.scalars().all():
        tc_result = await db.execute(
            select(TestCase).where(TestCase.question_id == question.id).order_by(TestCase.order_index)
        )
        questions.append({
            "id": str(question.id),
            "title": question.title,
            "body": question.body,
            "question_type": question.question_type,
            "language": question.language,
            "starter_code": question.starter_code,
            "points": question.points,
            "order_index": question.order_index,
            "options": question.options,
            "correct_answer": question.correct_answer,
            "test_cases": [
                {
                    "id": str(tc.id),
                    "description": tc.description,
                    "input_data": tc.input_data,
                    "expected_output": tc.expected_output,
                    "is_hidden": tc.is_hidden,
                    "points": tc.points,
                    "order_index": tc.order_index,
                }
                for tc in tc_result.scalars().all()
            ],
        })

    rubric_result = await db.execute(select(Rubric).where(Rubric.exam_id == exam_id))
    rubric = rubric_result.scalar_one_or_none()
    rubric_payload = None
    if rubric:
        crit_result = await db.execute(
            select(RubricCriterion).where(RubricCriterion.rubric_id == rubric.id).order_by(RubricCriterion.order_index)
        )
        rubric_payload = {
            "id": str(rubric.id),
            "description": rubric.description,
            "deterministic_weight": rubric.deterministic_weight,
            "ai_weight": rubric.ai_weight,
            "criteria": [
                {
                    "id": str(c.id),
                    "name": c.name,
                    "description": c.description,
                    "max_points": c.max_points,
                    "ai_hint": c.ai_hint,
                    "order_index": c.order_index,
                }
                for c in crit_result.scalars().all()
            ],
        }

    return {
        "id": str(exam.id),
        "course_id": str(exam.course_id),
        "title": exam.title,
        "description": exam.description,
        "status": exam.status,
        "starts_at": exam.starts_at,
        "ends_at": exam.ends_at,
        "duration_minutes": exam.duration_minutes,
        "total_points": exam.total_points,
        "randomize_questions": exam.randomize_questions,
        "show_hints": exam.show_hints,
        "ai_tutor_enabled": exam.ai_tutor_enabled,
        "created_at": exam.created_at,
        "questions": questions,
        "rubric": rubric_payload,
    }


# ── Helpers ──────────────────────────────────────────────────────────────────

def _add_questions(assignment_id, exam_id, questions, db):
    for q_data in questions:
        question = Question(
            assignment_id=assignment_id,
            exam_id=exam_id,
            title=q_data.title,
            body=q_data.body,
            question_type=q_data.question_type,
            language=q_data.language,
            starter_code=q_data.starter_code,
            points=q_data.points,
            order_index=q_data.order_index,
            options=q_data.options,
            correct_answer=q_data.correct_answer,
        )
        db.add(question)
        for i, tc_data in enumerate(q_data.test_cases):
            db.add(TestCase(
                question=question,
                description=tc_data.description,
                input_data=tc_data.input_data,
                expected_output=tc_data.expected_output,
                is_hidden=tc_data.is_hidden,
                points=tc_data.points,
                order_index=tc_data.order_index or i,
            ))


def _add_rubric(assignment_id, exam_id, rubric_data, db):
    rubric = Rubric(
        assignment_id=assignment_id,
        exam_id=exam_id,
        description=rubric_data.description,
        deterministic_weight=rubric_data.deterministic_weight,
        ai_weight=rubric_data.ai_weight,
    )
    db.add(rubric)
    for i, c_data in enumerate(rubric_data.criteria):
        db.add(RubricCriterion(
            rubric=rubric,
            name=c_data.name,
            description=c_data.description,
            max_points=c_data.max_points,
            ai_hint=c_data.ai_hint,
            order_index=c_data.order_index or i,
        ))
