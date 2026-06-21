import uuid
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.grade import HintRequest, HintResponse
from app.services.auth_service import get_current_verified_user
from app.services.ai_tutor_service import get_hint

router = APIRouter(prefix="/ai-tutor", tags=["ai-tutor"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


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
