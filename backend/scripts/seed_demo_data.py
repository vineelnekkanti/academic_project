import asyncio
import os
from pathlib import Path
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from dotenv import load_dotenv

# Load environment variables from project-root .env, then provide local defaults.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=False)
os.environ.setdefault("APP_SECRET_KEY", "dev-app-secret-key-change-me")
os.environ.setdefault("JWT_SECRET_KEY", "dev-jwt-secret-key-change-me")
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://academicode:academicode@localhost:5432/academicode",
)

from app.core.security import hash_password
from app.database import AsyncSessionLocal
from app.models.assignment import (
    Assignment,
    AssignmentStatus,
    Exam,
    Question,
    QuestionType,
    TestCase,
)
from app.models.course import Course, CourseStatus, Enrollment, EnrollmentRole
from app.models.user import User, UserRole

PROF_EMAIL = "prof.demo@academicode.local"
PROF_PASSWORD = "ProfDemoPass1!"
STUDENT_EMAIL = "student.demo@academicode.local"
STUDENT_PASSWORD = "StudentDemoPass1!"


async def get_or_create_user(db, *, email: str, name: str, role: UserRole, password: str) -> User:
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    if user:
        user.name = name
        user.role = role
        user.email_verified = True
        if not user.hashed_password:
            user.hashed_password = hash_password(password)
        return user

    user = User(
        email=email,
        name=name,
        role=role,
        email_verified=True,
        hashed_password=hash_password(password),
    )
    db.add(user)
    await db.flush()
    return user


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        professor = await get_or_create_user(
            db,
            email=PROF_EMAIL,
            name="Demo Professor",
            role=UserRole.PROFESSOR,
            password=PROF_PASSWORD,
        )
        student = await get_or_create_user(
            db,
            email=STUDENT_EMAIL,
            name="Demo Student",
            role=UserRole.STUDENT,
            password=STUDENT_PASSWORD,
        )

        course_result = await db.execute(
            select(Course).where(Course.code == "DEMO101", Course.term == "Fall 2026")
        )
        course = course_result.scalar_one_or_none()
        if not course:
            course = Course(
                professor_id=professor.id,
                code="DEMO101",
                name="Intro to Coding Demo",
                description="Seeded demo course for end-to-end testing.",
                term="Fall 2026",
                status=CourseStatus.ACTIVE,
                enroll_code="DEMO2026",
                late_submission_policy="penalty",
                late_penalty_percent_per_day=10,
                resubmission_policy="multiple",
                appeal_window_days=7,
                default_language="python",
            )
            db.add(course)
            await db.flush()

        enrollment_result = await db.execute(
            select(Enrollment).where(Enrollment.course_id == course.id, Enrollment.user_id == student.id)
        )
        if not enrollment_result.scalar_one_or_none():
            db.add(
                Enrollment(
                    course_id=course.id,
                    user_id=student.id,
                    role=EnrollmentRole.STUDENT,
                    is_active=True,
                )
            )

        assignment_result = await db.execute(
            select(Assignment).where(Assignment.course_id == course.id, Assignment.title == "Warmup: Sum Two Integers")
        )
        assignment = assignment_result.scalar_one_or_none()
        if not assignment:
            assignment = Assignment(
                course_id=course.id,
                title="Warmup: Sum Two Integers",
                description="Read two integers from stdin and print their sum.",
                status=AssignmentStatus.PUBLISHED,
                available_at=datetime.now(timezone.utc) - timedelta(days=1),
                due_at=datetime.now(timezone.utc) + timedelta(days=14),
                max_attempts=5,
                total_points=10,
                grading_confidence_threshold=0.85,
            )
            db.add(assignment)
            await db.flush()

            question = Question(
                assignment_id=assignment.id,
                title="Q1: Add Numbers",
                body="Input contains two integers. Print their sum.",
                question_type=QuestionType.CODE,
                language="python",
                starter_code="a, b = map(int, input().split())\n# print your result",
                points=10,
                order_index=0,
            )
            db.add(question)
            await db.flush()

            db.add_all(
                [
                    TestCase(
                        question_id=question.id,
                        description="small positive integers",
                        input_data="2 3",
                        expected_output="5",
                        is_hidden=False,
                        points=5,
                        order_index=0,
                    ),
                    TestCase(
                        question_id=question.id,
                        description="includes zero",
                        input_data="0 7",
                        expected_output="7",
                        is_hidden=False,
                        points=5,
                        order_index=1,
                    ),
                ]
            )

        exam_result = await db.execute(
            select(Exam).where(Exam.course_id == course.id, Exam.title == "Demo Midterm")
        )
        exam = exam_result.scalar_one_or_none()
        if not exam:
            exam = Exam(
                course_id=course.id,
                title="Demo Midterm",
                description="Single-question seeded exam.",
                status=AssignmentStatus.PUBLISHED,
                starts_at=datetime.now(timezone.utc) - timedelta(hours=1),
                ends_at=datetime.now(timezone.utc) + timedelta(hours=2),
                duration_minutes=60,
                total_points=10,
                randomize_questions=True,
                show_hints=False,
                ai_tutor_enabled=False,
                auto_submit_on_expiry=True,
                grading_confidence_threshold=0.85,
            )
            db.add(exam)
            await db.flush()

            exam_question = Question(
                exam_id=exam.id,
                title="Exam Q1: Multiply",
                body="Input contains two integers. Print their product.",
                question_type=QuestionType.CODE,
                language="python",
                starter_code="x, y = map(int, input().split())\n# print your result",
                points=10,
                order_index=0,
            )
            db.add(exam_question)
            await db.flush()

            db.add(
                TestCase(
                    question_id=exam_question.id,
                    description="basic multiply",
                    input_data="3 4",
                    expected_output="12",
                    is_hidden=False,
                    points=10,
                    order_index=0,
                )
            )

        await db.commit()

        print("Seed complete.")
        print(f"Professor: {PROF_EMAIL} / {PROF_PASSWORD}")
        print(f"Student:   {STUDENT_EMAIL} / {STUDENT_PASSWORD}")
        print(f"Course ID: {course.id}")
        print(f"Enroll code: {course.enroll_code}")


if __name__ == "__main__":
    asyncio.run(seed())
