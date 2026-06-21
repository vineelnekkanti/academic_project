"""
Grading Orchestrator — the central coordinator for all grading pipelines.

Flow:
1. Run deterministic test cases (always, primary score)
2. Run AI rubric scoring (if enabled and rubric exists)
3. Compute composite score + confidence
4. Route to human review if confidence < threshold
5. Persist Grade record
"""
import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.assignment import Assignment, Exam, Question, TestCase, Rubric, RubricCriterion
from app.models.submission import Submission, SubmissionState
from app.models.grade import Grade, GradeStatus, GradeComponent, Feedback
from app.models.audit import AuditAction
from app.services.grading.deterministic import grade_deterministic
from app.services.grading.ai_scorer import grade_with_ai
from app.services import audit_service
from app.core.exceptions import GradingError


async def grade_submission(
    submission_id: uuid.UUID,
    db: AsyncSession,
) -> Grade:
    """
    Full grading pipeline for one submission.
    Persists grade to DB and returns the Grade object.
    """
    # Load submission + related entities
    sub_result = await db.execute(
        select(Submission).where(Submission.id == submission_id)
    )
    submission = sub_result.scalar_one_or_none()
    if not submission:
        raise GradingError(f"Submission {submission_id} not found")

    question_result = await db.execute(
        select(Question).where(Question.id == submission.question_id)
    )
    question = question_result.scalar_one_or_none()
    if not question:
        raise GradingError("Question not found")

    # Load test cases
    tc_result = await db.execute(
        select(TestCase).where(TestCase.question_id == question.id)
    )
    test_cases_raw = tc_result.scalars().all()
    test_cases = [
        {
            "id": str(tc.id),
            "input_data": tc.input_data,
            "expected_output": tc.expected_output,
            "points": tc.points,
            "is_hidden": tc.is_hidden,
        }
        for tc in test_cases_raw
    ]

    # Determine rubric from assignment or exam
    rubric = await _get_rubric(submission, db)
    rubric_criteria = []
    if rubric:
        crit_result = await db.execute(
            select(RubricCriterion).where(RubricCriterion.rubric_id == rubric.id)
        )
        rubric_criteria = [
            {
                "id": str(c.id),
                "name": c.name,
                "description": c.description,
                "max_points": c.max_points,
                "ai_hint": c.ai_hint,
            }
            for c in crit_result.scalars().all()
        ]

    max_score = question.points

    # ── Step 1: Deterministic grading ─────────────────────────────────────
    det_result = await grade_deterministic(
        code=submission.code,
        language=submission.language,
        test_cases=test_cases,
    )

    det_weight = rubric.deterministic_weight if rubric else 1.0
    ai_weight = rubric.ai_weight if rubric else 0.0

    # ── Step 2: AI rubric scoring (only if rubric criteria exist) ─────────
    ai_result = None
    ai_score_value = None
    confidence = 1.0

    if rubric_criteria and ai_weight > 0:
        det_summary = f"{sum(1 for r in det_result['test_results'] if r['passed'])} / {len(test_cases)} tests passed"
        try:
            ai_result = await grade_with_ai(
                code=submission.code,
                language=submission.language,
                question_body=question.body,
                rubric_criteria=rubric_criteria,
                deterministic_summary=det_summary,
            )
            ai_score_value = ai_result["score_ratio"] * max_score
            confidence = ai_result["confidence"]
        except GradingError:
            # AI failure: fall back to deterministic only
            ai_weight = 0.0
            det_weight = 1.0
            confidence = 0.5  # Force human review on AI failure

    # ── Step 3: Composite score ────────────────────────────────────────────
    det_score_value = det_result["score_ratio"] * max_score

    if ai_result and ai_weight > 0:
        total_score = (det_score_value * det_weight) + (ai_score_value * ai_weight)
    else:
        total_score = det_score_value

    total_score = round(min(total_score, max_score), 2)

    # ── Step 4: Confidence and routing ────────────────────────────────────
    # Get threshold from assignment or exam
    threshold = await _get_confidence_threshold(submission, db)
    needs_review = confidence < threshold

    grade_status = GradeStatus.IN_REVIEW if needs_review else GradeStatus.APPROVED

    # ── Step 5: Persist grade ──────────────────────────────────────────────
    grade = Grade(
        submission_id=submission.id,
        deterministic_score=det_score_value,
        ai_score=ai_score_value,
        total_score=total_score,
        max_score=max_score,
        confidence=confidence,
        ai_rationale=ai_result.get("rationale") if ai_result else None,
        test_results={
            "deterministic": det_result["test_results"],
            "ai_criteria": ai_result.get("criteria_scores") if ai_result else [],
        },
        status=grade_status,
        graded_by_model=ai_result.get("model_used") if ai_result else None,
    )
    db.add(grade)
    await db.flush()

    # Persist rubric components
    if ai_result and ai_result.get("criteria_scores"):
        for cs in ai_result["criteria_scores"]:
            db.add(GradeComponent(
                grade_id=grade.id,
                criterion_id=uuid.UUID(cs["criterion_id"]) if cs.get("criterion_id") else None,
                criterion_name=cs.get("name", ""),
                earned_points=cs["earned"],
                max_points=cs["max"],
                rationale=cs.get("rationale"),
            ))

    # Generate auto-feedback
    feedback_text = _build_auto_feedback(det_result, ai_result)
    db.add(Feedback(grade_id=grade.id, auto_feedback=feedback_text))

    # Update submission state
    submission.state = SubmissionState.IN_REVIEW if needs_review else SubmissionState.GRADED

    await audit_service.log_event(
        db=db,
        action=AuditAction.GRADE_CREATED,
        resource_type="grade",
        resource_id=str(grade.id),
        course_id=submission.course_id,
        after_snapshot={"total_score": total_score, "confidence": confidence, "status": grade_status},
    )

    return grade


async def _get_rubric(submission: Submission, db: AsyncSession) -> Rubric | None:
    if submission.assignment_id:
        result = await db.execute(select(Rubric).where(Rubric.assignment_id == submission.assignment_id))
    elif submission.exam_id:
        result = await db.execute(select(Rubric).where(Rubric.exam_id == submission.exam_id))
    else:
        return None
    return result.scalar_one_or_none()


async def _get_confidence_threshold(submission: Submission, db: AsyncSession) -> float:
    if submission.assignment_id:
        result = await db.execute(select(Assignment.grading_confidence_threshold).where(Assignment.id == submission.assignment_id))
    elif submission.exam_id:
        result = await db.execute(select(Exam.grading_confidence_threshold).where(Exam.id == submission.exam_id))
    else:
        return 0.85
    val = result.scalar_one_or_none()
    return val if val is not None else 0.85


def _build_auto_feedback(det_result: dict, ai_result: dict | None) -> str:
    lines = []
    passed = sum(1 for r in det_result["test_results"] if r["passed"])
    total = len(det_result["test_results"])
    lines.append(f"Deterministic tests: {passed}/{total} passed.")

    for r in det_result["test_results"]:
        if not r["passed"] and r.get("output") and r.get("expected"):
            lines.append(f"  - Test {r['test_case_id'][:8]}: expected '{r['expected']}', got '{r['output']}'")

    if ai_result and ai_result.get("rationale"):
        lines.append(f"\nCode quality notes: {ai_result['rationale']}")

    return "\n".join(lines)
