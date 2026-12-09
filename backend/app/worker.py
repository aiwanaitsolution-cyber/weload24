from celery import Celery

from app.core.config import get_settings
from app.db import SessionLocal
from app.models import Notification, User
from app.services.dispatch import retry_open_dispatches
from app.services.notifications import send_expo_push

settings = get_settings()
celery_app = Celery("weload24", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.update(task_serializer="json", accept_content=["json"], result_serializer="json", timezone="Asia/Kolkata", enable_utc=True)
celery_app.conf.beat_schedule = {
    "dispatch-open-orders": {"task": "weload24.dispatch.retry_open_orders", "schedule": 10.0},
}


@celery_app.task(name="weload24.notifications.dispatch")
def dispatch_notification(notification_id: str) -> str:
    with SessionLocal() as db:
        notification = db.get(Notification, notification_id)
        if not notification:
            return notification_id
        user = db.get(User, notification.user_id)
        if user and user.push_token:
            send_expo_push(user.push_token, notification.title, notification.body, {"kind": notification.kind})
    return notification_id


@celery_app.task(name="weload24.settlements.build_weekly_payouts")
def build_weekly_payouts(week_start: str) -> str:
    return week_start


@celery_app.task(name="weload24.dispatch.retry_open_orders")
def retry_open_orders() -> int:
    with SessionLocal() as db:
        changed = retry_open_dispatches(db)
        db.commit()
        return changed
