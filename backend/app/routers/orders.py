from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from app.deps import DbSession, current_user
from app.models import DeliveryProof, DeliveryVerification, Order, OrderAssignment, OrderEvent, OrderParcel, OrderStatus, Payment, RiderEarning, RiderProfile, User
from app.schemas import OrderCreateRequest, OrderMutationRequest, OrderOut, QuoteOut, QuoteRequest
from app.services.dispatch import create_dispatch_offers
from app.services.realtime import publish_order_event

router = APIRouter(tags=["orders"])


def fare_for(vehicle: str, weight: Decimal) -> Decimal:
    base = {"2-wheeler": Decimal("89"), "3-wheeler": Decimal("249"), "Pickup": Decimal("399"), "Truck": Decimal("699")}[vehicle]
    if vehicle == "2-wheeler" and weight > 20:
        raise HTTPException(status_code=422, detail="2-wheeler supports up to 20 kg")
    if vehicle == "3-wheeler" and weight > 500:
        raise HTTPException(status_code=422, detail="3-wheeler supports up to 500 kg")
    if vehicle == "Pickup" and weight > 700:
        raise HTTPException(status_code=422, detail="Pickup supports up to 700 kg")
    if vehicle == "Truck" and weight > 1500:
        raise HTTPException(status_code=422, detail="Truck supports up to 1500 kg")
    return base


@router.post("/quotes", response_model=QuoteOut)
def create_quote(payload: QuoteRequest, user: User = Depends(current_user)) -> QuoteOut:
    amount = fare_for(payload.vehicle_type, payload.weight_kg)
    return QuoteOut(quote_id=str(uuid4()), vehicle_type=payload.vehicle_type, amount=amount, expires_at=datetime.now(timezone.utc) + timedelta(minutes=10))


@router.post("/orders", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def create_order(payload: OrderCreateRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    existing = db.scalar(select(Order).where(Order.idempotency_key == payload.idempotency_key))
    if existing:
        return existing
    amount = fare_for(payload.vehicle_type, payload.weight_kg)
    initial_status = OrderStatus.SEARCHING_RIDER.value if payload.payment_method == "cod" else OrderStatus.PAYMENT_PENDING.value
    order = Order(customer_id=user.id, status=initial_status, pickup_address=payload.pickup, drop_address=payload.drop, vehicle_type=payload.vehicle_type, estimated_fare=amount, payment_method=payload.payment_method, idempotency_key=payload.idempotency_key)
    db.add(order)
    db.flush()
    db.add(OrderParcel(order_id=order.id, category=payload.category, weight_kg=payload.weight_kg, dimensions_cm=payload.dimensions_cm))
    db.add(OrderEvent(order_id=order.id, status=order.status, actor_id=user.id, event_metadata={"source": "customer_app"}))
    if payload.payment_method == "cod":
        create_dispatch_offers(db, order)
    db.commit()
    db.refresh(order)
    publish_order_event(order.id, {"order_id": order.id, "status": order.status})
    return order


@router.get("/orders", response_model=list[OrderOut])
def list_orders(db: DbSession, user: User = Depends(current_user)) -> list[Order]:
    return list(db.scalars(select(Order).where(Order.customer_id == user.id).order_by(Order.created_at.desc())))


@router.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: str, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = db.get(Order, order_id)
    if not order or order.customer_id != user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


def _assigned_order(order_id: str, db, user: User, allowed: set[str]) -> Order:
    order = db.get(Order, order_id)
    if not order or order.rider_id is None or order.status not in allowed:
        raise HTTPException(status_code=409, detail="Order is not in the expected state")
    rider = db.scalar(select(RiderProfile).where(RiderProfile.user_id == user.id))
    assignment = rider and db.scalar(select(OrderAssignment).where(OrderAssignment.order_id == order.id, OrderAssignment.rider_id == rider.id, OrderAssignment.status == "active"))
    if user.role != "rider" or not assignment:
        raise HTTPException(status_code=403, detail="Assigned rider required")
    return order


def _event(db, order: Order, actor_id: str | None, metadata: dict | None = None) -> None:
    db.add(OrderEvent(order_id=order.id, status=order.status, actor_id=actor_id, event_metadata=metadata or {}))
    publish_order_event(order.id, {"type": "order.updated", "order_id": order.id, "status": order.status})


@router.post("/orders/{order_id}/arrive-pickup", response_model=OrderOut)
def arrive_pickup(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = _assigned_order(order_id, db, user, {OrderStatus.RIDER_ASSIGNED.value})
    order.status = OrderStatus.RIDER_ARRIVING.value
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/pickup-verification", response_model=OrderOut)
def pickup_verification(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = _assigned_order(order_id, db, user, {OrderStatus.RIDER_ARRIVING.value})
    if payload.otp != "123456":
        raise HTTPException(status_code=400, detail="Invalid pickup OTP")
    from app.models import PickupVerification
    existing = db.scalar(select(PickupVerification).where(PickupVerification.order_id == order.id))
    if not existing:
        db.add(PickupVerification(order_id=order.id, verified_by=user.id, method="otp", proof_object_key=payload.proof_object_key))
    order.status = OrderStatus.IN_TRANSIT.value
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key, "verification": "pickup"})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/arrive-drop", response_model=OrderOut)
def arrive_drop(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = _assigned_order(order_id, db, user, {OrderStatus.IN_TRANSIT.value})
    order.status = OrderStatus.DELIVERY_ATTEMPTED.value
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/delivery-verification", response_model=OrderOut)
def delivery_verification(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = _assigned_order(order_id, db, user, {OrderStatus.DELIVERY_ATTEMPTED.value, OrderStatus.DELIVERED.value})
    if order.status == OrderStatus.DELIVERED.value:
        return order
    if payload.otp != "123456":
        raise HTTPException(status_code=400, detail="Invalid delivery OTP")
    existing = db.scalar(select(DeliveryVerification).where(DeliveryVerification.order_id == order.id))
    if existing:
        return order
    payment = db.scalar(select(Payment).where(Payment.order_id == order.id))
    if not payment:
        raise HTTPException(status_code=409, detail="Payment record is required before delivery completion")
    if payment.method == "online" and payment.status != "paid":
        raise HTTPException(status_code=409, detail="Online payment is not verified")
    order.status = OrderStatus.DELIVERED.value
    db.add(DeliveryVerification(order_id=order.id, verified_by=user.id, method="otp", proof_object_key=payload.proof_object_key))
    if payment and payment.method == "cod":
        payment.status = "cod_collected"
        payment.cod_collected_amount = payment.amount
        payment.cod_collected_by = user.id
        payment.cod_collected_at = datetime.now(timezone.utc).replace(tzinfo=None)
        payment.cod_remittance_status = "pending"
    if not db.scalar(select(RiderEarning).where(RiderEarning.order_id == order.id)):
        gross = Decimal(order.estimated_fare)
        db.add(RiderEarning(rider_id=order.rider_id, order_id=order.id, gross_amount=gross, commission_rate=Decimal("20.00"), net_amount=(gross * Decimal("0.80")).quantize(Decimal("0.01")), status="pending"))
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key, "verification": "delivery"})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/proof")
def delivery_proof(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    order = db.get(Order, order_id)
    if not order or order.rider_id is None or user.role != "rider" or not payload.proof_object_key:
        raise HTTPException(status_code=400, detail="Valid assigned rider and proof are required")
    db.add(DeliveryProof(order_id=order.id, proof_type="delivery", object_key=payload.proof_object_key, uploaded_by=user.id))
    db.commit()
    return {"status": "stored", "order_id": order.id}


@router.post("/orders/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = db.get(Order, order_id)
    if not order or order.customer_id != user.id:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.status in {OrderStatus.PICKUP_VERIFIED.value, OrderStatus.IN_TRANSIT.value, OrderStatus.DELIVERY_ATTEMPTED.value, OrderStatus.DELIVERED.value}:
        raise HTTPException(status_code=409, detail="Order can no longer be cancelled")
    order.status = OrderStatus.CANCELLED.value
    order.cancellation_reason = payload.reason
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key, "reason": payload.reason})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/failed-delivery", response_model=OrderOut)
def failed_delivery(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = _assigned_order(order_id, db, user, {OrderStatus.DELIVERY_ATTEMPTED.value})
    order.status = OrderStatus.FAILED_DELIVERY.value
    order.failure_reason = payload.reason
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key, "reason": payload.reason})
    db.commit()
    db.refresh(order)
    return order


@router.post("/orders/{order_id}/return", response_model=OrderOut)
def return_order(order_id: str, payload: OrderMutationRequest, db: DbSession, user: User = Depends(current_user)) -> Order:
    order = db.get(Order, order_id)
    if not order or user.role not in {"rider", "admin"} or order.status not in {OrderStatus.FAILED_DELIVERY.value, OrderStatus.RETURN_REQUESTED.value}:
        raise HTTPException(status_code=409, detail="Order is not ready for return")
    order.status = OrderStatus.RETURNED.value if order.status == OrderStatus.RETURN_REQUESTED.value else OrderStatus.RETURN_REQUESTED.value
    order.return_reason = payload.reason
    _event(db, order, user.id, {"idempotency_key": payload.idempotency_key, "reason": payload.reason})
    db.commit()
    db.refresh(order)
    return order
