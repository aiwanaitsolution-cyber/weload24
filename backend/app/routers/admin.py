import pyotp
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select

from app.core.security import create_admin_access_token, decrypt_secret, encrypt_secret, hash_password, verify_password
from app.deps import DbSession, current_admin, require_role
from app.models import AdminUser, AuditLog, CallRequest, KycStatus, Order, Payment, Payout, Refund, RiderEarning, RiderKycCase, RiderProfile, SupportTicket, User
from app.schemas import AdminAuthResponse, AdminLoginRequest, AdminTwoFactorSetup, AdminTwoFactorVerify, PayoutBatchRequest, RefundCreateRequest
from app.services.payments import PaymentProviderError, create_refund

router = APIRouter(prefix="/admin", tags=["admin"])


@router.post("/auth/login", response_model=AdminAuthResponse)
def admin_login(payload: AdminLoginRequest, db: DbSession) -> AdminAuthResponse:
    admin = db.scalar(select(AdminUser).where(AdminUser.email == payload.email.lower().strip()))
    if not admin or not admin.is_active or not verify_password(payload.password, admin.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin credentials")
    if admin.totp_secret_encrypted:
        if not payload.totp_code or not pyotp.TOTP(decrypt_secret(admin.totp_secret_encrypted)).verify(payload.totp_code, valid_window=1):
            return AdminAuthResponse(access_token="", requires_2fa=True)
    return AdminAuthResponse(access_token=create_admin_access_token(admin.id))


@router.post("/auth/2fa/setup", response_model=AdminTwoFactorSetup)
def setup_2fa(db: DbSession, admin: AdminUser = Depends(current_admin)) -> AdminTwoFactorSetup:
    secret = pyotp.random_base32()
    admin.totp_secret_encrypted = encrypt_secret(secret)
    db.add(AuditLog(admin_id=admin.id, action="admin.2fa.setup", entity_type="admin_user", entity_id=admin.id, after_value={"enabled": True}))
    db.commit()
    return AdminTwoFactorSetup(secret=secret, otpauth_url=pyotp.TOTP(secret).provisioning_uri(name=admin.email, issuer_name="WeLoad24"))


@router.post("/auth/2fa/verify")
def verify_2fa(payload: AdminTwoFactorVerify, db: DbSession, admin: AdminUser = Depends(current_admin)) -> dict[str, bool]:
    if not admin.totp_secret_encrypted or not pyotp.TOTP(decrypt_secret(admin.totp_secret_encrypted)).verify(payload.code, valid_window=1):
        raise HTTPException(status_code=401, detail="Invalid 2FA code")
    return {"verified": True}


@router.get("/kyc")
def list_kyc(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.execute(select(RiderKycCase, RiderProfile, User).join(RiderProfile, RiderProfile.id == RiderKycCase.rider_id).join(User, User.id == RiderProfile.user_id).order_by(RiderKycCase.created_at.desc())).all()
    return [{"id": case.id, "status": case.status, "rider_id": rider.id, "name": user.name, "phone": user.phone, "created_at": case.created_at} for case, rider, user in rows]


@router.get("/overview")
def overview(db: DbSession, _: AdminUser = Depends(current_admin)) -> dict:
    return {
        "orders": {"total": db.scalar(select(func.count()).select_from(Order)) or 0, "active": db.scalar(select(func.count()).select_from(Order).where(Order.status.not_in({"delivered", "cancelled", "returned", "refunded"}))) or 0},
        "riders": {"total": db.scalar(select(func.count()).select_from(RiderProfile)) or 0, "online": db.scalar(select(func.count()).select_from(RiderProfile).where(RiderProfile.online.is_(True))) or 0},
        "customers": db.scalar(select(func.count()).select_from(User).where(User.role == "customer")) or 0,
        "pending_kyc": db.scalar(select(func.count()).select_from(RiderKycCase).where(RiderKycCase.status.in_({"submitted", "under_review", "correction_required"}))) or 0,
        "payments_pending": db.scalar(select(func.count()).select_from(Payment).where(Payment.status.in_({"pending", "cod_pending"}))) or 0,
        "support_open": db.scalar(select(func.count()).select_from(SupportTicket).where(SupportTicket.status != "resolved")) or 0,
    }


@router.get("/orders")
def admin_orders(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.scalars(select(Order).order_by(Order.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "status": row.status, "customer_id": row.customer_id, "rider_id": row.rider_id, "vehicle_type": row.vehicle_type, "fare": row.estimated_fare, "payment_method": row.payment_method, "created_at": row.created_at} for row in rows]


@router.get("/customers")
def admin_customers(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.scalars(select(User).where(User.role == "customer").order_by(User.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "name": row.name, "phone": row.phone, "email": row.email, "active": row.is_active, "created_at": row.created_at} for row in rows]


@router.get("/riders")
def admin_riders(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.execute(select(RiderProfile, User).join(User, User.id == RiderProfile.user_id).order_by(RiderProfile.created_at.desc()).limit(100)).all()
    return [{"id": rider.id, "user_id": user.id, "name": user.name, "phone": user.phone, "kyc_status": rider.kyc_status, "online": rider.online, "location_ready": rider.location_ready, "city": rider.city} for rider, user in rows]


@router.get("/payments")
def admin_payments(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.scalars(select(Payment).order_by(Payment.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "order_id": row.order_id, "amount": row.amount, "method": row.method, "status": row.status, "provider_order_id": row.provider_order_id, "created_at": row.created_at} for row in rows]


@router.get("/support")
def admin_support(db: DbSession, _: AdminUser = Depends(current_admin)) -> list[dict]:
    rows = db.scalars(select(SupportTicket).order_by(SupportTicket.created_at.desc()).limit(100)).all()
    return [{"id": row.id, "requester_id": row.requester_id, "order_id": row.order_id, "subject": row.subject, "status": row.status, "priority": row.priority, "created_at": row.created_at} for row in rows]


@router.get("/reports")
def admin_reports(db: DbSession, _: AdminUser = Depends(current_admin)) -> dict:
    revenue = db.scalar(select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.status == "paid")) or 0
    cod = db.scalar(select(func.coalesce(func.sum(Payment.amount), 0)).where(Payment.status == "cod_pending")) or 0
    delivered = db.scalar(select(func.count()).select_from(Order).where(Order.status == "delivered")) or 0
    cancelled = db.scalar(select(func.count()).select_from(Order).where(Order.status == "cancelled")) or 0
    return {"gross_revenue": revenue, "cod_outstanding": cod, "delivered_orders": delivered, "cancelled_orders": cancelled}


@router.post("/payments/{payment_id}/refund")
def refund_payment(payment_id: str, payload: RefundCreateRequest, db: DbSession, admin: AdminUser = Depends(current_admin)) -> dict:
    payment = db.get(Payment, payment_id)
    if not payment or payment.status != "paid":
        raise HTTPException(status_code=409, detail="Only paid payments can be refunded")
    amount = payload.amount or payment.amount
    if amount <= 0 or amount > payment.amount:
        raise HTTPException(status_code=422, detail="Invalid refund amount")
    provider_reference = None
    if payment.provider_payment_id:
        try:
            provider_reference = create_refund(payment.provider_payment_id, int(amount * 100)).get("id")
        except PaymentProviderError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
    refund = Refund(payment_id=payment.id, amount=amount, reason=payload.reason, provider_reference=provider_reference, status="submitted")
    db.add(refund)
    db.add(AuditLog(admin_id=admin.id, action="payment.refund", entity_type="payment", entity_id=payment.id, after_value={"refund_amount": str(amount), "reason": payload.reason}, reason=payload.reason))
    db.commit()
    return {"id": refund.id, "status": refund.status, "amount": refund.amount}


@router.post("/payouts/batch")
def create_payout_batch(payload: PayoutBatchRequest, db: DbSession, admin: AdminUser = Depends(current_admin)) -> dict[str, int | str]:
    earnings = db.scalars(select(RiderEarning).where(RiderEarning.status == "pending")).all()
    created = 0
    for earning in earnings:
        db.add(Payout(rider_id=earning.rider_id, amount=earning.net_amount, week_start=payload.week_start, status="queued"))
        earning.status = "batched"
        created += 1
    db.add(AuditLog(admin_id=admin.id, action="payout.batch.create", entity_type="payout_batch", entity_id=str(payload.week_start.date()), after_value={"count": created, "week_start": str(payload.week_start.date())}))
    db.commit()
    return {"created": created, "week_start": str(payload.week_start.date())}


@router.post("/kyc/{case_id}/decision")
def decide_kyc(case_id: str, payload: dict, db: DbSession, admin: AdminUser = Depends(current_admin)) -> dict:
    case = db.get(RiderKycCase, case_id)
    if not case or payload.get("status") not in {KycStatus.APPROVED.value, KycStatus.REJECTED.value, KycStatus.CORRECTION_REQUIRED.value}:
        raise HTTPException(status_code=422, detail="Invalid KYC decision")
    before = {"status": case.status, "rejection_reason": case.rejection_reason}
    case.status = payload["status"]
    case.rejection_reason = payload.get("reason")
    case.reviewer_id = admin.id
    rider = db.get(RiderProfile, case.rider_id)
    rider.kyc_status = case.status
    db.add(AuditLog(admin_id=admin.id, action="kyc.decision", entity_type="rider_kyc_case", entity_id=case.id, before_value=before, after_value={"status": case.status, "rejection_reason": case.rejection_reason}, reason=payload.get("reason")))
    db.commit()
    return {"id": case.id, "status": case.status}
