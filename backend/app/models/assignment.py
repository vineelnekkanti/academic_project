import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, Boolean, DateTime, Integer, Float, Enum as SAEnum, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class QuestionType(str, Enum):
    CODE = "code"
    MULTIPLE_CHOICE = "multiple_choice"
    FILL_IN_THE_BLANK = "fill_in_the_blank"


class AssignmentStatus(str, Enum):
    DRAFT = "draft"
    PUBLISHED = "published"
    CLOSED = "closed"
    GRADED = "graded"
    RELEASED = "released"
    ARCHIVED = "archived"


class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[AssignmentStatus] = mapped_column(SAEnum(AssignmentStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=AssignmentStatus.DRAFT, nullable=False)
    available_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    max_attempts: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    total_points: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    grading_confidence_threshold: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    course: Mapped["Course"] = relationship("Course", back_populates="assignments")
    questions: Mapped[list["Question"]] = relationship("Question", back_populates="assignment", cascade="all, delete-orphan")
    rubric: Mapped["Rubric | None"] = relationship("Rubric", back_populates="assignment", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (Index("ix_assignments_course_status", "course_id", "status"),)


class Exam(Base):
    __tablename__ = "exams"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[AssignmentStatus] = mapped_column(SAEnum(AssignmentStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=AssignmentStatus.DRAFT, nullable=False)
    starts_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, default=120)
    total_points: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    randomize_questions: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    show_hints: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Always False for exams
    ai_tutor_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Always False for exams
    auto_submit_on_expiry: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    grading_confidence_threshold: Mapped[float] = mapped_column(Float, default=0.85, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    course: Mapped["Course"] = relationship("Course", back_populates="exams")
    questions: Mapped[list["Question"]] = relationship("Question", back_populates="exam", cascade="all, delete-orphan")
    rubric: Mapped["Rubric | None"] = relationship("Rubric", back_populates="exam", uselist=False, cascade="all, delete-orphan")
    sessions: Mapped[list["ExamSession"]] = relationship("ExamSession", back_populates="exam")

    __table_args__ = (Index("ix_exams_course_status", "course_id", "status"),)


class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("assignments.id", ondelete="CASCADE"), nullable=True)
    exam_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id", ondelete="CASCADE"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    question_type: Mapped[QuestionType] = mapped_column(SAEnum(QuestionType, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False, default=QuestionType.CODE)
    language: Mapped[str] = mapped_column(String(10), default="python", nullable=False)
    starter_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    points: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    options: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # For MCQ options
    correct_answer: Mapped[str | None] = mapped_column(Text, nullable=True)  # For FITB

    assignment: Mapped["Assignment | None"] = relationship("Assignment", back_populates="questions")
    exam: Mapped["Exam | None"] = relationship("Exam", back_populates="questions")
    test_cases: Mapped[list["TestCase"]] = relationship("TestCase", back_populates="question", cascade="all, delete-orphan")
    submissions: Mapped[list["Submission"]] = relationship("Submission", back_populates="question")


class TestCase(Base):
    __tablename__ = "test_cases"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id", ondelete="CASCADE"), nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    input_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    expected_output: Mapped[str] = mapped_column(Text, nullable=False)
    is_hidden: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)  # Hidden test cases not shown to student
    points: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    question: Mapped["Question"] = relationship("Question", back_populates="test_cases")


class Rubric(Base):
    __tablename__ = "rubrics"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    assignment_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("assignments.id", ondelete="CASCADE"), nullable=True, unique=True)
    exam_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("exams.id", ondelete="CASCADE"), nullable=True, unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    deterministic_weight: Mapped[float] = mapped_column(Float, default=0.6, nullable=False)
    ai_weight: Mapped[float] = mapped_column(Float, default=0.4, nullable=False)

    assignment: Mapped["Assignment | None"] = relationship("Assignment", back_populates="rubric")
    exam: Mapped["Exam | None"] = relationship("Exam", back_populates="rubric")
    criteria: Mapped[list["RubricCriterion"]] = relationship("RubricCriterion", back_populates="rubric", cascade="all, delete-orphan")


class RubricCriterion(Base):
    __tablename__ = "rubric_criteria"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    rubric_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("rubrics.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    max_points: Mapped[float] = mapped_column(Float, nullable=False)
    ai_hint: Mapped[str | None] = mapped_column(Text, nullable=True)  # Guidance for AI scorer
    order_index: Mapped[int] = mapped_column(Integer, default=0)

    rubric: Mapped["Rubric"] = relationship("Rubric", back_populates="criteria")


