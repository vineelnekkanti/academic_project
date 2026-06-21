import uuid
from datetime import datetime
from pydantic import BaseModel, field_validator


class TestCaseCreate(BaseModel):
    description: str | None = None
    input_data: str | None = None
    expected_output: str
    is_hidden: bool = False
    points: float = 1.0
    order_index: int = 0


class RubricCriterionCreate(BaseModel):
    name: str
    description: str
    max_points: float
    ai_hint: str | None = None
    order_index: int = 0


class RubricCreate(BaseModel):
    description: str | None = None
    deterministic_weight: float = 0.6
    ai_weight: float = 0.4
    criteria: list[RubricCriterionCreate] = []


class QuestionCreate(BaseModel):
    title: str
    body: str
    question_type: str = "code"
    language: str = "python"
    starter_code: str | None = None
    points: float = 1.0
    order_index: int = 0
    options: dict | None = None
    correct_answer: str | None = None
    test_cases: list[TestCaseCreate] = []

    @field_validator("language")
    @classmethod
    def validate_language(cls, v: str) -> str:
        allowed = {"python", "r"}
        if v.lower() not in allowed:
            raise ValueError(f"Language must be one of {allowed}")
        return v.lower()


class AssignmentCreate(BaseModel):
    title: str
    description: str | None = None
    available_at: datetime | None = None
    due_at: datetime | None = None
    max_attempts: int = 1
    grading_confidence_threshold: float = 0.85
    questions: list[QuestionCreate] = []
    rubric: RubricCreate | None = None


class ExamCreate(BaseModel):
    title: str
    description: str | None = None
    starts_at: datetime | None = None
    ends_at: datetime | None = None
    duration_minutes: int = 120
    randomize_questions: bool = True
    grading_confidence_threshold: float = 0.85
    questions: list[QuestionCreate] = []
    rubric: RubricCreate | None = None


class AssignmentOut(BaseModel):
    id: uuid.UUID
    course_id: uuid.UUID
    title: str
    description: str | None
    status: str
    available_at: datetime | None
    due_at: datetime | None
    max_attempts: int
    total_points: float
    created_at: datetime

    class Config:
        from_attributes = True


class ExamOut(BaseModel):
    id: uuid.UUID
    course_id: uuid.UUID
    title: str
    description: str | None
    status: str
    starts_at: datetime | None
    ends_at: datetime | None
    duration_minutes: int
    total_points: float
    randomize_questions: bool
    created_at: datetime

    class Config:
        from_attributes = True
