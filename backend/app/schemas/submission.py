import uuid
from datetime import datetime
from pydantic import BaseModel


class SubmitCodeRequest(BaseModel):
    code: str
    language: str


class RunCodeRequest(BaseModel):
    """For practice/preview runs that don't create a submission record."""
    code: str
    language: str
    question_id: uuid.UUID


class RunCodeResponse(BaseModel):
    output: str | None
    error: str | None
    test_results: list[dict] | None
    execution_time_ms: int


class SubmissionOut(BaseModel):
    id: uuid.UUID
    question_id: uuid.UUID
    student_id: uuid.UUID
    course_id: uuid.UUID
    code: str | None = None
    language: str
    attempt_number: int
    state: str
    submitted_at: datetime
    is_late: bool
    execution_output: str | None
    execution_error: str | None
    execution_time_ms: int | None = None

    class Config:
        from_attributes = True


class ExamSessionStart(BaseModel):
    exam_id: uuid.UUID


class ExamSessionOut(BaseModel):
    id: uuid.UUID
    exam_id: uuid.UUID
    student_id: uuid.UUID
    started_at: datetime
    expires_at: datetime
    question_order: list[str] | None

    class Config:
        from_attributes = True
