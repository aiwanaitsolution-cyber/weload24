from fastapi import APIRouter

from app.deps import DbSession, current_user
from app.models import User
from app.schemas import PushTokenRequest, UserOut
from fastapi import Depends

router = APIRouter(tags=["account"])


@router.get("/me", response_model=UserOut)
def get_me(user: User = Depends(current_user)) -> User:
    return user


@router.patch("/me/profile", response_model=UserOut)
def update_profile(payload: dict, db: DbSession, user: User = Depends(current_user)) -> User:
    for key in ("name", "email"):
        if key in payload:
            setattr(user, key, payload[key])
    db.commit()
    db.refresh(user)
    return user


@router.post("/push-token")
def register_push_token(payload: PushTokenRequest, db: DbSession, user: User = Depends(current_user)) -> dict[str, bool]:
    user.push_token = payload.token
    db.commit()
    return {"registered": True}
