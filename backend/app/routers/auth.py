from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.core.security import create_access_token
from app.deps import DbSession
from app.models import OtpPurpose, OtpRequest, RiderProfile, User, UserRole
from app.schemas import AuthResponse, SendOtpRequest, VerifyOtpRequest
from app.services.msg91 import Msg91Error, send_otp as provider_send_otp, verify_otp as provider_verify_otp
from app.core.config import get_settings

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/send-otp", status_code=status.HTTP_202_ACCEPTED)
def send_otp(payload: SendOtpRequest, db: DbSession) -> dict[str, str]:
    settings = get_settings()
    if settings.otp_mode.lower() == "demo":
        provider_request_id = f"demo-{uuid4()}"
    else:
        try:
            provider_request_id = provider_send_otp(payload.phone)
        except Msg91Error as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
    request = OtpRequest(phone=payload.phone, purpose=OtpPurpose.LOGIN.value, provider_request_id=provider_request_id, expires_at=datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(minutes=10))
    db.add(request)
    db.commit()
    response = {"status": "accepted", "provider": settings.otp_mode.lower(), "request_id": provider_request_id}
    if settings.otp_mode.lower() == "demo":
        response["demo_otp"] = settings.demo_otp
    return response


@router.post("/verify-otp", response_model=AuthResponse)
def verify_otp(payload: VerifyOtpRequest, db: DbSession) -> AuthResponse:
    latest = db.scalar(select(OtpRequest).where(OtpRequest.phone == payload.phone, OtpRequest.purpose == OtpPurpose.LOGIN.value, OtpRequest.verified_at.is_(None)).order_by(OtpRequest.created_at.desc()))
    if not latest or latest.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=400, detail="OTP request expired or missing")
    if payload.request_id and payload.request_id != latest.provider_request_id:
        raise HTTPException(status_code=400, detail="OTP request does not match")
    if latest.attempts >= 5:
        raise HTTPException(status_code=429, detail="Too many OTP attempts")
    latest.attempts += 1
    settings = get_settings()
    if settings.otp_mode.lower() == "demo":
        valid = payload.otp == settings.demo_otp
    else:
        try:
            valid = provider_verify_otp(payload.phone, payload.otp)
        except Msg91Error as exc:
            db.commit()
            raise HTTPException(status_code=502, detail=str(exc)) from exc
    if not valid:
        db.commit()
        raise HTTPException(status_code=401, detail="Invalid OTP")
    latest.verified_at = datetime.now(timezone.utc).replace(tzinfo=None)
    user = db.scalar(select(User).where(User.phone == payload.phone))
    if not user:
        user = User(phone=payload.phone, role=payload.role)
        db.add(user)
        db.flush()
    elif user.role != payload.role and user.role != UserRole.ADMIN.value:
        raise HTTPException(status_code=409, detail="Phone is already registered for another role")
    if payload.role == UserRole.RIDER.value and not db.scalar(select(RiderProfile).where(RiderProfile.user_id == user.id)):
        db.add(RiderProfile(user_id=user.id))
    db.commit()
    db.refresh(user)
    return AuthResponse(access_token=create_access_token(user.id, user.role), user=user)
