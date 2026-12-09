import json
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select

from app.deps import DbSession, current_user
from app.models import Order, OrderStatus, Payment, User
from app.schemas import PaymentCreateRequest, PaymentOut, PaymentVerifyRequest
from app.services.payments import PaymentProviderError, create_order as create_provider_order, verify_signature
from app.services.realtime import publish_order_event
from app.services.dispatch import create_dispatch_offers

router = APIRouter(tags=["payments"])


@router.get("/payments")
def list_payments(db: DbSession, user: User = Depends(current_user)) -> list[dict]:
    payments = db.scalars(select(Payment).join(Order, Payment.order_id == Order.id).where(Order.customer_id == user.id).order_by(Payment.created_at.desc())).all()
    return [{"payment_id": p.id, "order_id": p.order_id, "status": p.status, "method": p.method, "amount": p.amount, "provider_order_id": p.provider_order_id, "created_at": p.created_at} for p in payments]


@router.post("/payments/create", response_model=PaymentOut)
def create_payment(payload: PaymentCreateRequest, db: DbSession, user: User = Depends(current_user)) -> PaymentOut:
    order = db.get(Order, payload.order_id)
    if not order or order.customer_id != user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    existing = db.scalar(select(Payment).where(Payment.order_id == order.id))
    if existing:
        return PaymentOut(payment_id=existing.id, status=existing.status, method=existing.method, provider_order_id=existing.provider_order_id, amount=existing.amount)
    payment = Payment(order_id=order.id, amount=order.estimated_fare, method=payload.method, status="pending")
    if payload.method == "cod":
        payment.status = "cod_pending"
        if order.status == OrderStatus.PAYMENT_PENDING.value:
            order.status = OrderStatus.SEARCHING_RIDER.value
            create_dispatch_offers(db, order)
    else:
        try:
            provider = create_provider_order(int(Decimal(order.estimated_fare) * 100), order.id)
        except PaymentProviderError as exc:
            raise HTTPException(status_code=503, detail=str(exc)) from exc
        payment.provider_order_id = provider["id"]
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return PaymentOut(payment_id=payment.id, status=payment.status, method=payment.method, provider_order_id=payment.provider_order_id, amount=payment.amount)


@router.post("/payments/verify", response_model=PaymentOut)
def verify_payment(payload: PaymentVerifyRequest, db: DbSession, user: User = Depends(current_user)) -> PaymentOut:
    payment = db.get(Payment, payload.payment_id)
    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")
    order = db.get(Order, payment.order_id)
    if not order or order.customer_id != user.id or payment.provider_order_id != payload.razorpay_order_id:
        raise HTTPException(status_code=404, detail="Payment not found")
    try:
        verify_signature({"razorpay_order_id": payload.razorpay_order_id, "razorpay_payment_id": payload.razorpay_payment_id, "razorpay_signature": payload.razorpay_signature})
    except PaymentProviderError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    payment.provider_payment_id = payload.razorpay_payment_id
    payment.status = "paid"
    order.status = OrderStatus.SEARCHING_RIDER.value
    create_dispatch_offers(db, order)
    db.commit()
    publish_order_event(order.id, {"order_id": order.id, "status": order.status, "payment_status": payment.status})
    return PaymentOut(payment_id=payment.id, status=payment.status, method=payment.method, provider_order_id=payment.provider_order_id, amount=payment.amount)


@router.post("/payments/webhook/razorpay")
async def razorpay_webhook(request: Request, db: DbSession) -> dict[str, bool]:
    settings = __import__("app.core.config", fromlist=["get_settings"]).get_settings()
    body = await request.body()
    signature = request.headers.get("x-razorpay-signature")
    if not settings.razorpay_webhook_secret or not signature:
        raise HTTPException(status_code=503, detail="Razorpay webhook is not configured")
    import hmac, hashlib
    expected = hmac.new(settings.razorpay_webhook_secret.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, signature):
        raise HTTPException(status_code=401, detail="Invalid webhook signature")
    data = json.loads(body)
    entity = data.get("payload", {}).get("payment", {}).get("entity", {})
    provider_payment_id = entity.get("id")
    if provider_payment_id:
        payment = db.scalar(select(Payment).where(Payment.provider_payment_id == provider_payment_id))
        if payment:
            payment.status = "paid" if data.get("event") == "payment.captured" else payment.status
            db.commit()
    return {"accepted": True}
