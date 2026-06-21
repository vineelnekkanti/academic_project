import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.audit import AuditEvent
from app.models.user import User, UserRole
from app.services.auth_service import get_current_verified_user
from app.core.exceptions import ForbiddenError

router = APIRouter(prefix="/audit", tags=["audit"])
CurrentUser = Annotated[User, Depends(get_current_verified_user)]


@router.get("/events")
async def list_audit_events(
    course_id: uuid.UUID | None = Query(None),
    resource_type: str | None = Query(None),
    limit: int = Query(100, le=500),
    offset: int = Query(0),
    current_user: CurrentUser = Depends(get_current_verified_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve audit log entries.
    Platform admins can see all events.
    Professors can see events scoped to their courses.
    """
    if current_user.role not in (UserRole.PLATFORM_ADMIN, UserRole.PROFESSOR):
        raise ForbiddenError("Audit access restricted to admins and professors")

    query = select(AuditEvent).order_by(AuditEvent.created_at.desc())

    if course_id:
        query = query.where(AuditEvent.course_id == course_id)
    if resource_type:
        query = query.where(AuditEvent.resource_type == resource_type)

    # Professors can only view events for their own courses
    if current_user.role == UserRole.PROFESSOR and not course_id:
        from app.models.course import Course
        course_result = await db.execute(
            select(Course.id).where(Course.professor_id == current_user.id)
        )
        course_ids = [row[0] for row in course_result.all()]
        query = query.where(AuditEvent.course_id.in_(course_ids))

    query = query.offset(offset).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()

    return [
        {
            "id": str(e.id),
            "action": e.action,
            "resource_type": e.resource_type,
            "resource_id": e.resource_id,
            "actor_id": str(e.actor_id) if e.actor_id else None,
            "course_id": str(e.course_id) if e.course_id else None,
            "created_at": e.created_at.isoformat(),
            "after_snapshot": e.after_snapshot,
        }
        for e in events
    ]
