import uuid
from datetime import datetime
from pydantic import BaseModel, field_validator


class CourseCreate(BaseModel):
    code: str
    name: str
    term: str
    description: str | None = None
    default_language: str = "python"
    late_submission_policy: str = "reject"
    late_penalty_percent_per_day: float = 0.0
    resubmission_policy: str = "none"
    appeal_window_days: int = 5

    @field_validator("default_language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        allowed = {"python", "r"}
        if v.lower() not in allowed:
            raise ValueError(f"Language must be one of {allowed}")
        return v.lower()


class CourseUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    late_submission_policy: str | None = None
    late_penalty_percent_per_day: float | None = None
    resubmission_policy: str | None = None
    appeal_window_days: int | None = None


class CourseOut(BaseModel):
    id: uuid.UUID
    code: str
    name: str
    term: str
    description: str | None
    status: str
    enroll_code: str
    default_language: str
    late_submission_policy: str
    resubmission_policy: str
    appeal_window_days: int
    created_at: datetime

    class Config:
        from_attributes = True


class EnrollmentOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    course_id: uuid.UUID
    role: str
    enrolled_at: datetime

    class Config:
        from_attributes = True


class EnrollStudentsRequest(BaseModel):
    """Used for individual student enrollment."""
    user_email: str
    role: str = "student"


class BulkEnrollRow(BaseModel):
    email: str
    name: str
    zid: str | None = None
    role: str = "student"
