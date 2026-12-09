from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy import select

from app.deps import DbSession, current_user
from app.models import Notification, User

router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.get("")
def list_notifications(db: DbSession, user: User = Depends(current_user)) -> list[dict]:
    rows = db.scalars(select(Notification).where(Notification.user_id == user.id).order_by(Notification.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "title": row.title, "body": row.body, "kind": row.kind, "read": row.read_at is not None, "created_at": row.created_at} for row in rows]


@router.post("/{notification_id}/read")
def mark_read(notification_id: str, db: DbSession, user: User = Depends(current_user)) -> dict[str, bool]:
    row = db.scalar(select(Notification).where(Notification.id == notification_id, Notification.user_id == user.id))
    if row:
        row.read_at = datetime.now(timezone.utc).replace(tzinfo=None)
        db.commit()
    return {"read": True}
