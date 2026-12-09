from fastapi import APIRouter, Depends

from app.deps import DbSession, current_user
from app.models import SupportMessage, SupportTicket, User
from app.schemas import SupportTicketCreate

router = APIRouter(prefix="/support", tags=["support"])


@router.post("/tickets")
def create_ticket(payload: SupportTicketCreate, db: DbSession, user: User = Depends(current_user)) -> dict:
    ticket = SupportTicket(requester_id=user.id, order_id=payload.order_id, subject=payload.subject)
    db.add(ticket)
    db.flush()
    db.add(SupportMessage(ticket_id=ticket.id, sender_id=user.id, body=payload.message))
    db.commit()
    return {"id": ticket.id, "status": ticket.status}


@router.get("/tickets")
def list_tickets(db: DbSession, user: User = Depends(current_user)) -> list[dict]:
    return [{"id": t.id, "subject": t.subject, "status": t.status, "priority": t.priority, "created_at": t.created_at} for t in db.query(SupportTicket).filter(SupportTicket.requester_id == user.id).order_by(SupportTicket.created_at.desc()).all()]
