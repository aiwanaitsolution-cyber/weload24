from fastapi import APIRouter, HTTPException, Depends

from app.deps import DbSession, current_user
from app.models import CallRequest, User
from app.schemas import CallRequestCreate
from app.services.exotel import ExotelError, request_call

router = APIRouter(prefix="/support", tags=["support-calls"])


@router.post("/calls")
def create_call(payload: CallRequestCreate, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    try:
        provider_id = request_call(user.phone, "support")
    except ExotelError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    call = CallRequest(requester_id=user.id, order_id=payload.order_id, provider_call_id=provider_id, status="requested")
    db.add(call)
    db.commit()
    return {"id": call.id, "status": call.status}
