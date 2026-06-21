import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, Boolean, DateTime, Float, Enum as SAEnum, ForeignKey, JSON, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class GradeStatus(str, Enum):
    PENDING = "pending"
    IN_REVIEW = "in_review"
    APPROVED = "approved"
    OVERRIDDEN = "overridden"
    RELEASED = "released"


class AppealStatus(str, Enum):
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    RESOLVED_UPHELD = "resolved_upheld"
    RESOLVED_ADJUSTED = "resolved_adjusted"
    RESOLVED_DENIED = "resolved_denied"


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("submissions.id", ondelete="CASCADE"), nullable=False, unique=True)

    deterministic_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    ai_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    total_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    max_score: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)  # 0-1 scale
    ai_rationale: Mapped[str | None] = mapped_column(Text, nullable=True)
    test_results: Mapped[dict | None] = mapped_column(JSON, nullable=True)  # Detailed test pass/fail data
    status: Mapped[GradeStatus] = mapped_column(SAEnum(GradeStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=GradeStatus.PENDING, nullable=False)
    graded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    released_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    graded_by_model: Mapped[str | None] = mapped_column(String(50), nullable=True)  # AI model version used

    submission: Mapped["Submission"] = relationship("Submission", back_populates="grade")
    components: Mapped[list["GradeComponent"]] = relationship("GradeComponent", back_populates="grade", cascade="all, delete-orphan")
    override: Mapped["GradeOverride | None"] = relationship("GradeOverride", back_populates="grade", uselist=False, cascade="all, delete-orphan")
    feedback: Mapped["Feedback | None"] = relationship("Feedback", back_populates="grade", uselist=False, cascade="all, delete-orphan")
    appeal: Mapped["Appeal | None"] = relationship("Appeal", back_populates="grade", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (Index("ix_grades_status", "status"),)


class GradeComponent(Base):
    """Per rubric-criterion breakdown of a grade."""
    __tablename__ = "grade_components"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grade_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grades.id", ondelete="CASCADE"), nullable=False)
    criterion_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("rubric_criteria.id"), nullable=True)
    criterion_name: Mapped[str] = mapped_column(String(100), nullable=False)
    earned_points: Mapped[float] = mapped_column(Float, nullable=False)
    max_points: Mapped[float] = mapped_column(Float, nullable=False)
    rationale: Mapped[str | None] = mapped_column(Text, nullable=True)

    grade: Mapped["Grade"] = relationship("Grade", back_populates="components")


class GradeOverride(Base):
    """Immutable record of a manual grade override by professor/TA."""
    __tablename__ = "grade_overrides"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grade_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grades.id", ondelete="CASCADE"), nullable=False, unique=True)
    actor_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    old_score: Mapped[float] = mapped_column(Float, nullable=False)
    new_score: Mapped[float] = mapped_column(Float, nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)  # Mandatory reason
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    grade: Mapped["Grade"] = relationship("Grade", back_populates="override")
    actor: Mapped["User"] = relationship("User")


class Feedback(Base):
    __tablename__ = "feedbacks"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grade_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grades.id", ondelete="CASCADE"), nullable=False, unique=True)
    auto_feedback: Mapped[str | None] = mapped_column(Text, nullable=True)
    manual_comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    grade: Mapped["Grade"] = relationship("Grade", back_populates="feedback")


class Appeal(Base):
    __tablename__ = "appeals"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    grade_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("grades.id", ondelete="RESTRICT"), nullable=False, unique=True)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    evidence_code: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[AppealStatus] = mapped_column(SAEnum(AppealStatus, native_enum=False, values_callable=lambda x: [e.value for e in x]), default=AppealStatus.SUBMITTED, nullable=False)
    reviewer_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    adjusted_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    grade: Mapped["Grade"] = relationship("Grade", back_populates="appeal")
    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])
    reviewer: Mapped["User | None"] = relationship("User", foreign_keys=[reviewer_id])

    __table_args__ = (Index("ix_appeals_status", "status"),)


