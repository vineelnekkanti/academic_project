import uuid
from datetime import datetime
from pydantic import BaseModel, model_validator


class GradeOut(BaseModel):
    id: uuid.UUID
    submission_id: uuid.UUID
    deterministic_score: float | None
    ai_score: float | None
    total_score: float
    max_score: float
    confidence: float
    status: str
    ai_rationale: str | None
    test_results: dict | None
    graded_at: datetime
    released_at: datetime | None

    class Config:
        from_attributes = True


class GradeOverrideRequest(BaseModel):
    new_score: float
    reason: str  # Mandatory — no empty string allowed

    @model_validator(mode="after")
    def reason_must_not_be_blank(self) -> "GradeOverrideRequest":
        if not self.reason or not self.reason.strip():
            raise ValueError("Override reason cannot be empty")
        return self


class GradeReleaseRequest(BaseModel):
    """Release grades for a whole assignment or exam."""
    assignment_id: uuid.UUID | None = None
    exam_id: uuid.UUID | None = None


class AppealRequest(BaseModel):
    reason: str
    evidence_code: str | None = None


class AppealOut(BaseModel):
    id: uuid.UUID
    grade_id: uuid.UUID
    student_id: uuid.UUID
    reason: str
    status: str
    submitted_at: datetime
    resolved_at: datetime | None

    class Config:
        from_attributes = True


class AppealResolveRequest(BaseModel):
    status: str  # "resolved_upheld" | "resolved_adjusted" | "resolved_denied"
    resolution_note: str
    adjusted_score: float | None = None


class HintRequest(BaseModel):
    question_id: uuid.UUID
    course_id: uuid.UUID
    code_so_far: str | None = None
    error_message: str | None = None
    hint_number: int = 1  # 1, 2, or 3
    is_exam: bool = False


class HintResponse(BaseModel):
    hint: str
    hint_number: int
    hints_remaining: int
