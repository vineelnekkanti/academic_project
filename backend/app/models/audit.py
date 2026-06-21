import uuid
from datetime import datetime
from enum import Enum
from sqlalchemy import String, Text, DateTime, Enum as SAEnum, ForeignKey, JSON, Index, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database import Base


class AuditAction(str, Enum):
    USER_REGISTERED = "user_registered"
    USER_LOGIN = "user_login"
    USER_LOGIN_FAILED = "user_login_failed"
    USER_LOCKED = "user_locked"
    USER_EMAIL_VERIFIED = "user_email_verified"
    ROLE_GRANTED = "role_granted"
    ROLE_REVOKED = "role_revoked"
    COURSE_CREATED = "course_created"
    COURSE_UPDATED = "course_updated"
    COURSE_ARCHIVED = "course_archived"
    ASSIGNMENT_PUBLISHED = "assignment_published"
    EXAM_PUBLISHED = "exam_published"
    SUBMISSION_RECEIVED = "submission_received"
    GRADE_CREATED = "grade_created"
    GRADE_APPROVED = "grade_approved"
    GRADE_OVERRIDDEN = "grade_overridden"
    GRADE_RELEASED = "grade_released"
    APPEAL_SUBMITTED = "appeal_submitted"
    APPEAL_RESOLVED = "appeal_resolved"
    CONFIG_CHANGED = "config_changed"
    DATA_EXPORTED = "data_exported"


class AuditEvent(Base):
    """Immutable audit log. No update or delete operations permitted."""
    __tablename__ = "audit_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    actor_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    action: Mapped[AuditAction] = mapped_column(SAEnum(AuditAction, native_enum=False, values_callable=lambda x: [e.value for e in x]), nullable=False)
    resource_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    course_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="SET NULL"), nullable=True)
    before_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    after_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    ip_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)  # SHA-256 of IP for privacy
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    actor: Mapped["User | None"] = relationship("User", foreign_keys=[actor_id])

    __table_args__ = (
        Index("ix_audit_actor_created", "actor_id", "created_at"),
        Index("ix_audit_course_action", "course_id", "action"),
        Index("ix_audit_resource", "resource_type", "resource_id"),
    )


class AIInteractionLog(Base):
    """Logs every AI tutor request and response for audit and quality review."""
    __tablename__ = "ai_interaction_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    student_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="RESTRICT"), nullable=False)
    question_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("questions.id", ondelete="RESTRICT"), nullable=False)
    course_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("courses.id", ondelete="RESTRICT"), nullable=False)
    prompt_hash: Mapped[str] = mapped_column(String(64), nullable=False)  # Hash of prompt for dedup / abuse detection
    response_preview: Mapped[str] = mapped_column(Text, nullable=False)  # First 500 chars for review
    tokens_used: Mapped[int] = mapped_column(Integer, nullable=False)
    model_used: Mapped[str] = mapped_column(String(50), nullable=False)
    hint_number: Mapped[int] = mapped_column(Integer, nullable=False)
    flagged_for_review: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)

    student: Mapped["User"] = relationship("User", foreign_keys=[student_id])

    __table_args__ = (
        Index("ix_ai_log_student_course", "student_id", "course_id"),
    )


class JobExecutionLog(Base):
    """Tracks async grading and notification job executions."""
    __tablename__ = "job_execution_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_type: Mapped[str] = mapped_column(String(50), nullable=False)
    resource_id: Mapped[str] = mapped_column(String(36), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)  # queued|running|success|failed
    attempt_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_job_log_type_status", "job_type", "status"),
    )


