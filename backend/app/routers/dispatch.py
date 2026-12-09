from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select

from app.deps import DbSession, current_user
from app.models import Order, OrderAssignment, OrderEvent, OrderParcel, OrderStatus, RiderLocation, RiderOffer, RiderProfile, User
from app.schemas import OfferAcceptRequest, RiderAvailabilityRequest, RiderLocationUpdate, RiderTaskOut
from app.services.dispatch import ACTIVE_ORDER_STATUSES, GPS_FRESHNESS_SECONDS, close_competing_offers, create_dispatch_offers, location_is_fresh, rider_has_active_order
from app.services.realtime import publish_order_event

router = APIRouter(tags=["dispatch"])


def rider_for(db, user: User) -> RiderProfile:
    rider = db.scalar(select(RiderProfile).where(RiderProfile.user_id == user.id))
    if not rider:
        raise HTTPException(status_code=403, detail="Rider profile required")
    if rider.kyc_status != "approved":
        raise HTTPException(status_code=403, detail="KYC approval required")
    return rider


@router.post("/rider/availability")
def availability(payload: RiderAvailabilityRequest, db: DbSession, user: User = Depends(current_user)) -> dict:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    rider = rider_for(db, user)
    if payload.online and not location_is_fresh(rider, datetime.now(timezone.utc).replace(tzinfo=None)):
        rider.online = False
        db.commit()
        return {"online": False, "eligible": False, "reason": "fresh_location_required", "location_fresh": False, "active_order_id": None}
    rider.online = payload.online
    db.commit()
    return {"online": rider.online, "eligible": rider.online and not rider_has_active_order(db, rider.id), "location_fresh": location_is_fresh(rider, datetime.now(timezone.utc).replace(tzinfo=None)), "active_order_id": None}


@router.post("/rider/location")
def location(payload: RiderLocationUpdate, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    if user.role != "rider":
        raise HTTPException(status_code=403, detail="Rider account required")
    rider = rider_for(db, user)
    captured_at = (payload.captured_at or datetime.now(timezone.utc)).replace(tzinfo=None)
    if payload.client_sequence < rider.location_sequence or (rider.last_location_captured_at and captured_at < rider.last_location_captured_at):
        return {"status": "ignored", "reason": "out_of_order"}
    received_at = datetime.now(timezone.utc).replace(tzinfo=None)
    rider.location_ready = True
    rider.last_location_at = received_at
    rider.last_location_captured_at = captured_at
    rider.last_latitude = payload.latitude
    rider.last_longitude = payload.longitude
    rider.location_sequence = payload.client_sequence
    db.add(RiderLocation(rider_id=rider.id, latitude=payload.latitude, longitude=payload.longitude, captured_at=captured_at, client_sequence=payload.client_sequence))
    db.commit()
    return {"status": "recorded", "location_fresh": "true"}


@router.get("/rider/tasks", response_model=list[RiderTaskOut])
def rider_tasks(db: DbSession, user: User = Depends(current_user)) -> list[RiderTaskOut]:
    rider = rider_for(db, user)
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    rows = db.execute(select(RiderOffer, Order, OrderParcel).join(Order, Order.id == RiderOffer.order_id).join(OrderParcel, OrderParcel.order_id == Order.id).where(RiderOffer.rider_id == rider.id, RiderOffer.status == "offered").order_by(RiderOffer.created_at.desc())).all()
    result = []
    for offer, order, parcel in rows:
        if offer.expires_at < now:
            offer.status = "expired"
            offer.closed_reason = "timeout"
            continue
        drop = order.drop_address or {}
        result.append(RiderTaskOut(offer_id=offer.id, order_id=order.id, status=offer.status, vehicle_type=order.vehicle_type, estimated_fare=order.estimated_fare, pickup=order.pickup_address, drop_area=drop.get("address"), receiver_name=drop.get("contactName"), receiver_phone_masked=(str(drop.get("contactPhone", ""))[-4:].rjust(10, "*") if drop.get("contactPhone") else None), category=parcel.category, weight_kg=parcel.weight_kg, expires_at=offer.expires_at, batch_number=offer.batch_number))
    db.commit()
    return result


@router.get("/rider/active-orders")
def rider_active_orders(db: DbSession, user: User = Depends(current_user)) -> list[dict]:
    rider = rider_for(db, user)
    orders = db.scalars(select(Order).where(Order.rider_id == rider.id, Order.status.in_(ACTIVE_ORDER_STATUSES)).order_by(Order.created_at.desc())).all()
    return [{"id": order.id, "status": order.status, "vehicle_type": order.vehicle_type, "estimated_fare": order.estimated_fare, "payment_method": order.payment_method, "created_at": order.created_at} for order in orders]


@router.get("/rider/earnings")
def rider_earnings(db: DbSession, user: User = Depends(current_user)) -> list[dict]:
    rider = rider_for(db, user)
    from app.models import RiderEarning
    rows = db.scalars(select(RiderEarning).where(RiderEarning.rider_id == rider.id).order_by(RiderEarning.created_at.desc())).all()
    return [{"id": row.id, "order_id": row.order_id, "gross_amount": row.gross_amount, "commission_rate": row.commission_rate, "net_amount": row.net_amount, "status": row.status, "created_at": row.created_at} for row in rows]


@router.post("/rider/offers/{offer_id}/accept")
def accept_offer(offer_id: str, payload: OfferAcceptRequest, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    rider = rider_for(db, user)
    offer = db.scalar(select(RiderOffer).where(RiderOffer.id == offer_id).with_for_update())
    if not offer or offer.rider_id != rider.id:
        raise HTTPException(status_code=409, detail="Offer is no longer available")
    if offer.status == "accepted" and offer.accept_idempotency_key == payload.idempotency_key:
        return {"order_id": offer.order_id, "status": OrderStatus.RIDER_ASSIGNED.value}
    order = db.scalar(select(Order).where(Order.id == offer.order_id).with_for_update())
    if offer.status != "offered" or offer.expires_at < datetime.now(timezone.utc).replace(tzinfo=None):
        raise HTTPException(status_code=409, detail="Offer is no longer available")
    if not rider.online or not location_is_fresh(rider, datetime.now(timezone.utc).replace(tzinfo=None)):
        raise HTTPException(status_code=409, detail="Rider is offline or location is stale")
    if rider_has_active_order(db, rider.id):
        raise HTTPException(status_code=409, detail="Rider already has an active delivery")
    if not order or order.status != OrderStatus.SEARCHING_RIDER.value:
        raise HTTPException(status_code=409, detail="Order is no longer assignable")
    if db.scalar(select(OrderAssignment).where(OrderAssignment.order_id == offer.order_id).with_for_update()):
        raise HTTPException(status_code=409, detail="Order already assigned")
    offer.status = "accepted"
    offer.accepted_at = datetime.now(timezone.utc).replace(tzinfo=None)
    offer.accept_idempotency_key = payload.idempotency_key
    db.add(OrderAssignment(order_id=offer.order_id, rider_id=rider.id))
    order.rider_id = rider.id
    order.status = OrderStatus.RIDER_ASSIGNED.value
    db.add(OrderEvent(order_id=order.id, status=order.status, actor_id=user.id, event_metadata={"offer_id": offer.id}))
    close_competing_offers(db, order.id, offer.id)
    db.commit()
    publish_order_event(order.id, {"order_id": order.id, "status": order.status, "rider_id": rider.id})
    return {"order_id": order.id, "status": order.status}


@router.post("/rider/offers/{offer_id}/reject")
def reject_offer(offer_id: str, db: DbSession, user: User = Depends(current_user)) -> dict[str, str]:
    rider = rider_for(db, user)
    offer = db.get(RiderOffer, offer_id)
    if not offer or offer.rider_id != rider.id or offer.status != "offered":
        raise HTTPException(status_code=404, detail="Offer not found")
    offer.status = "rejected"
    db.commit()
    return {"offer_id": offer.id, "status": offer.status}


@router.get("/orders/{order_id}/tracking")
def tracking(order_id: str, db: DbSession, user: User = Depends(current_user)) -> dict:
    order = db.get(Order, order_id)
    if not order or (order.customer_id != user.id and user.role != "rider"):
        raise HTTPException(status_code=404, detail="Order not found")
    events = db.scalars(select(OrderEvent).where(OrderEvent.order_id == order.id).order_by(OrderEvent.created_at.asc())).all()
    rider = db.get(RiderProfile, order.rider_id) if order.rider_id else None
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    rider_state = None
    if rider:
        rider_state = {"id": rider.id, "latitude": rider.last_latitude, "longitude": rider.last_longitude, "location_at": rider.last_location_at, "stale": not location_is_fresh(rider, now)}
    return {"order_id": order.id, "status": order.status, "rider": rider_state, "events": [{"status": event.status, "created_at": event.created_at, "metadata": event.event_metadata} for event in events]}
