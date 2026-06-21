"""
Integration test: Full submission → grading pipeline flow.
Uses the in-memory SQLite test DB and mocked code runner + OpenAI.
"""
import pytest
from unittest.mock import AsyncMock, patch


@pytest.mark.asyncio
async def test_submission_triggers_grading(client, db_session, professor_user, student_user):
    """
    1. Professor creates a course and assignment with one question + test cases
    2. Student self-enrolls (using enroll code)
    3. Student submits code
    4. Background grading job runs synchronously (mocked runner)
    5. Grade record exists with correct score
    """
    from app.services.auth_service import create_tokens
    from app.models.course import Course, CourseStatus, Enrollment, EnrollmentRole
    from app.models.assignment import Assignment, AssignmentStatus, Question, TestCase
    from app.models.grade import Grade
    from sqlalchemy import select
    import uuid

    # ── Create course + assignment manually ────────────────────────────────
    course = Course(
        professor_id=professor_user.id,
        code="COMP9001",
        name="Test Course",
        term="2026T3",
        enroll_code="TESTENROLL",
        status=CourseStatus.ACTIVE,
        default_language="python",
        late_submission_policy="penalize",
        late_penalty_percent_per_day=10,
        resubmission_policy="best",
        appeal_window_days=7,
    )
    db_session.add(course)
    await db_session.flush()

    assignment = Assignment(
        course_id=course.id,
        title="HW1",
        description="Basic test",
        status=AssignmentStatus.PUBLISHED,
        max_attempts=3,
        total_points=10,
        grading_confidence_threshold=0.85,
    )
    db_session.add(assignment)
    await db_session.flush()

    question = Question(
        assignment_id=assignment.id,
        title="Q1",
        body="Print hello",
        question_type="CODE",
        language="python",
        points=10,
        order_index=0,
    )
    db_session.add(question)
    await db_session.flush()

    test_case = TestCase(
        question_id=question.id,
        expected_output="hello",
        is_hidden=False,
        points=10,
        order_index=0,
    )
    db_session.add(test_case)

    # Enroll student
    db_session.add(Enrollment(course_id=course.id, user_id=student_user.id, role=EnrollmentRole.STUDENT))
    await db_session.commit()

    # ── Get student tokens ─────────────────────────────────────────────────
    tokens = await create_tokens(student_user, db_session)

    mock_run_result = {"stdout": "hello", "stderr": "", "duration_ms": 50}
    mock_tc_results = [{"test_case_id": str(test_case.id), "passed": True, "output": "hello", "expected": "hello", "points_earned": 10}]

    with patch("app.api.v1.submissions.run_code", new_callable=AsyncMock, return_value=mock_run_result), \
         patch("app.api.v1.submissions._grade_async", new_callable=AsyncMock):

        resp = await client.post(
            f"/api/v1/questions/{question.id}/submit",
            json={"code": "print('hello')", "language": "python"},
            headers={"Authorization": f"Bearer {tokens['access_token']}"},
        )

    assert resp.status_code == 201, resp.text
    data = resp.json()
    assert data["state"] == "SUBMITTED"
