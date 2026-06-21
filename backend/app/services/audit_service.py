import uuid
from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit import AuditEvent, AuditAction
from app.core.security import hash_ip


async def log_event(
    db: AsyncSession,
    action: AuditAction,
    resource_type: str,
    resource_id: str | None = None,
    actor_id: uuid.UUID | None = None,
    course_id: uuid.UUID | None = None,
    before_snapshot: dict | None = None,
    after_snapshot: dict | None = None,
    reason: str | None = None,
    ip: str | None = None,
) -> AuditEvent:
    event = AuditEvent(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=str(resource_id) if resource_id else None,
        course_id=course_id,
        before_snapshot=before_snapshot,
        after_snapshot=after_snapshot,
        reason=reason,
        ip_hash=hash_ip(ip) if ip else None,
    )
    db.add(event)
    # Flush to persist; caller commits
    await db.flush()
    return event
