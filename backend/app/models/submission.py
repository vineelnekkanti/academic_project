import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, Boolean, DateTime, Integer, Float, Enum as SAEnum, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class SubmissionState(str, Enum):
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    SUBMITTED = "submitted"
    GRADING = "grading"
    IN_REVIEW = "in_review"        # Low-confidence: awaiting human review
    GRADED = "graded"              # Auto-graded and approved
    RELEASED = "released"          # Feedback visible to student
    APPEALED = "appealed"
    APPEAL_RESOLVED = "appeal_resolved"


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id", ondelete="RESTRICT"), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="RESTRICT"), nullable=False)

    # Assignment or Exam reference (one must be set)
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("assignments.id"), nullable=True)
    exam_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id"), nullable=True)

    code: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    state: Mapped[SubmissionState] = mapped_column(SAEnum(SubmissionState, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=SubmissionState.SUBMITTED, nullable=False)

    # Execution results (stored after code run)
    execution_output: Mapped[str | None] = mapped_column(Text, nullable=True)
    execution_error: Mapped[str | None] = mapped_column(Text, nullable=True)
    execution_time_ms: Mapped[int | None] = mapped_column(Integer, nullable=True)

    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    is_late: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    question: Mapped["Question"] = relationship("Question", back_populates="submissions")
    student: Mapped["User"] = relationship("User", back_populates="submissions")
    grade: Mapped["Grade | None"] = relationship("Grade", back_populates="submission", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_submissions_student_question", "student_id", "question_id"),
        Index("ix_submissions_course_state", "course_id", "state"),
    )


class ExamSession(Base):
    """Tracks an individual student's exam attempt window."""
    __tablename__ = "exam_sessions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    exam_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id", ondelete="CASCADE"), nullable=False)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    was_auto_submitted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    question_order: Mapped[list | None] = mapped_column(JSON, nullable=True)  # Shuffled question ID list

    exam: Mapped["Exam"] = relationship("Exam", back_populates="sessions")
    student: Mapped["User"] = relationship("User")

    __table_args__ = (
        Index("ix_exam_sessions_exam_student", "exam_id", "student_id", unique=True),
    )


