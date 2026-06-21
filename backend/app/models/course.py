import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, Boolean, DateTime, Enum as SAEnum, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class CourseStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    ARCHIVED = "archived"


class EnrollmentRole(str, Enum):
    STUDENT = "student"
    TA = "ta"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    professor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    code: Mapped[str] = mapped_column(String(50), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    term: Mapped[str] = mapped_column(String(20), nullable=False)  # e.g. "Fall 2026"
    status: Mapped[CourseStatus] = mapped_column(SAEnum(CourseStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=CourseStatus.DRAFT, nullable=False)
    enroll_code: Mapped[str] = mapped_column(String(12), unique=True, nullable=False, index=True)

    # Policy configuration (professor-configurable)
    late_submission_policy: Mapped[str] = mapped_column(
        String(20), default="reject", nullable=False
    )  # "reject" | "penalty" | "override"
    late_penalty_percent_per_day: Mapped[float] = mapped_column(default=0.0, nullable=False)
    resubmission_policy: Mapped[str] = mapped_column(
        String(20), default="none", nullable=False
    )  # "none" | "one" | "multiple"
    appeal_window_days: Mapped[int] = mapped_column(default=5, nullable=False)
    default_language: Mapped[str] = mapped_column(String(10), default="python", nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    is_deleted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    # Relationships
    professor: Mapped["User"] = relationship("User", foreign_keys=[professor_id])
    enrollments: Mapped[list["Enrollment"]] = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")
    assignments: Mapped[list["Assignment"]] = relationship("Assignment", back_populates="course", cascade="all, delete-orphan")
    exams: Mapped[list["Exam"]] = relationship("Exam", back_populates="course", cascade="all, delete-orphan")

    __table_args__ = (
        Index("ix_courses_professor_term", "professor_id", "term"),
    )

    def __repr__(self) -> str:
        return f"<Course {self.code} {self.term}>"


class Enrollment(Base):
    __tablename__ = "enrollments"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[EnrollmentRole] = mapped_column(SAEnum(EnrollmentRole, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False, default=EnrollmentRole.STUDENT)
    enrolled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    course: Mapped["Course"] = relationship("Course", back_populates="enrollments")
    user: Mapped["User"] = relationship("User", back_populates="enrollments")

    __table_args__ = (
        Index("ix_enrollments_course_user", "course_id", "user_id", unique=True),
    )


