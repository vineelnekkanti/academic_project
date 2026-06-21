import random
import uuid
from typing import Annotated, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.grade import HintRequest, HintResponse
from app.services.auth_service import get_current_verified_user
from app.services.ai_tutor_service import get_hint
from app.config import get_settings

router = APIRouter(prefix="/ai-tutor", tags=["ai-tutor"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]
settings = get_settings()

_FALLBACK_HINTS = [
    "Great question! Before I answer, what do you think happens when you run that code?",
    "Good instinct! Try adding a print() statement to see what the value is at each step.",
    "Think about it this way: what does the function need to return? Work backwards from the expected output.",
    "That's a common confusion! In Python, variables inside a function don't affect variables outside by default. Does that change how you see the problem?",
    "Hint: pay attention to the data type. What type is the variable — int, str, or float? Sometimes a type mismatch causes unexpected behavior.",
    "You're on the right track. Try breaking the problem into smaller pieces and testing each one separately.",
    "What does the error message say exactly? Error messages usually point you right at the problem line.",
    "Can you describe in plain English what you want this code to do? Sometimes saying it out loud reveals the gap.",
]


class LessonChatRequest(BaseModel):
    lesson_title: str = ""
    user_message: str
    code_context: Optional[str] = None
    error_context: Optional[str] = None
    language: str = "python"


@router.post("/lesson-chat")
async def lesson_chat(
    body: LessonChatRequest,
    current_user: CurrentUser,
):
    """Socratic AI Buddy for lesson context — hints, explanations, Socratic dialogue."""
    if settings.openai_api_key and settings.feature_ai_grading_enabled:
        try:
            import openai
            client = openai.AsyncOpenAI(api_key=settings.openai_api_key)
            system = (
                f"You are a Socratic tutor helping a student learn '{body.lesson_title}'. "
                f"The course uses {body.language}. "
                "Never give away answers directly. Ask probing questions that guide the student "
                "to discover the answer themselves. Keep responses short (2-4 sentences max). "
                "Be encouraging and friendly — Gen-Z energy, not stiff academic tone."
            )
            user_content = body.user_message
            if body.code_context:
                user_content += f"\n\nCode context:\n```{body.language}\n{body.code_context}\n```"
            if body.error_context:
                user_content += f"\n\nError: {body.error_context}"

            resp = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user_content},
                ],
                max_tokens=200,
            )
            return {"response": resp.choices[0].message.content}
        except Exception:
            pass

    return {"response": random.choice(_FALLBACK_HINTS)}


@router.post("/hint", response_model=HintResponse)
async def request_hint(
    body: HintRequest,
    current_user: CurrentUser,
    db: AsyncSession = Depends(get_db),
):
    """
    Get an AI-generated conceptual hint for a coding question.
    Hard-blocked in exam mode — enforced by ai_tutor_service.
    """
    result = await get_hint(
        student_id=current_user.id,
        question_id=body.question_id,
        course_id=body.course_id,
        code_so_far=body.code_so_far,
        error_message=body.error_message,
        hint_number=body.hint_number,
        is_exam=body.is_exam,
        db=db,
    )
    return result
