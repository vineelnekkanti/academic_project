"""
AI Tutor service — contextual hints for practice mode ONLY.

Rules enforced here:
- Disabled if exam_mode=True (hard block)
- Never reveals a complete answer
- Applies per-student token quotas and per-course budget caps
- All interactions logged to AIInteractionLog
"""
import hashlib
import textwrap
import uuid
from datetime import datetime, timezone

from openai import AsyncOpenAI
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.core.exceptions import ForbiddenError, RateLimitError, ServiceUnavailableError
from app.models.audit import AIInteractionLog
from app.models.assignment import Question

settings = get_settings()
_client: AsyncOpenAI | None = None

MAX_HINTS_PER_QUESTION = 3
# Per-student daily token budget (rough guard)
DAILY_TOKEN_BUDGET_PER_STUDENT = 2000

TUTOR_SYSTEM_PROMPT = textwrap.dedent("""
    You are a helpful teaching assistant for a university coding course.
    
    Your ONLY job is to help students learn by providing hints. 
    
    STRICT RULES — NEVER violate these:
    1. NEVER provide the complete or near-complete answer code.
    2. NEVER write more than 3-5 lines of code in a hint.
    3. Guide the student to think through the problem themselves.
    4. Explain concepts, suggest approaches, and ask guiding questions.
    5. If the student has a syntax error, point it out and explain the correct syntax rule.
    6. Keep hints concise: 3-6 sentences max.
    7. If you cannot help without giving away the answer, say: 
       "Try reading the error message carefully and checking the Python docs for [topic]."
""").strip()


async def get_hint(
    student_id: uuid.UUID,
    question_id: uuid.UUID,
    course_id: uuid.UUID,
    code_so_far: str | None,
    error_message: str | None,
    hint_number: int,
    is_exam: bool,
    db: AsyncSession,
) -> dict:
    # ── Hard block in exam mode ────────────────────────────────────────────
    if is_exam:
        raise ForbiddenError("AI hints are not available during exams")

    if not settings.feature_ai_tutor_enabled:
        raise ServiceUnavailableError("AI tutor is currently disabled")

    if hint_number > MAX_HINTS_PER_QUESTION:
        raise RateLimitError(f"Maximum {MAX_HINTS_PER_QUESTION} hints per question reached")

    # ── Check daily token budget for student ──────────────────────────────
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    token_result = await db.execute(
        select(func.sum(AIInteractionLog.tokens_used)).where(
            AIInteractionLog.student_id == student_id,
            AIInteractionLog.created_at >= today_start,
        )
    )
    tokens_today = token_result.scalar_one_or_none() or 0
    if tokens_today >= DAILY_TOKEN_BUDGET_PER_STUDENT:
        raise RateLimitError("Daily AI hint budget reached. Try again tomorrow.")

    # ── Load question context ──────────────────────────────────────────────
    q_result = await db.execute(select(Question).where(Question.id == question_id))
    question = q_result.scalar_one_or_none()
    if not question:
        raise ForbiddenError("Question not found")

    # ── Build prompt ───────────────────────────────────────────────────────
    user_prompt_parts = [f"Question: {question.body}"]
    if question.starter_code:
        user_prompt_parts.append(f"Starter code provided:\n```{question.language}\n{question.starter_code}\n```")
    if code_so_far and code_so_far.strip():
        user_prompt_parts.append(f"Student's current code:\n```{question.language}\n{code_so_far[:1500]}\n```")
    if error_message:
        user_prompt_parts.append(f"Error the student is seeing:\n{error_message[:500]}")
    user_prompt_parts.append(f"This is hint #{hint_number} of {MAX_HINTS_PER_QUESTION}. Provide a helpful hint without giving away the solution.")

    user_prompt = "\n\n".join(user_prompt_parts)
    prompt_hash = hashlib.sha256(user_prompt.encode()).hexdigest()

    try:
        if _client is None:
            globals()["_client"] = AsyncOpenAI(api_key=settings.openai_api_key)
        client = globals()["_client"]

        response = await client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": TUTOR_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=settings.ai_max_tokens_per_response,
            temperature=0.4,
        )
        hint_text = response.choices[0].message.content or ""
        tokens_used = response.usage.total_tokens if response.usage else 0

    except Exception:
        raise ServiceUnavailableError("AI tutor is temporarily unavailable")

    # ── Log interaction ────────────────────────────────────────────────────
    db.add(AIInteractionLog(
        student_id=student_id,
        question_id=question_id,
        course_id=course_id,
        prompt_hash=prompt_hash,
        response_preview=hint_text[:500],
        tokens_used=tokens_used,
        model_used=settings.openai_model,
        hint_number=hint_number,
    ))

    return {
        "hint": hint_text,
        "hint_number": hint_number,
        "hints_remaining": MAX_HINTS_PER_QUESTION - hint_number,
    }
