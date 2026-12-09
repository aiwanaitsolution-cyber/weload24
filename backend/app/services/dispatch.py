from datetime import datetime, timedelta, timezone
from math import asin, cos, radians, sin, sqrt

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Order, OrderEvent, OrderStatus, RiderOffer, RiderProfile

DISPATCH_RADII_KM = (2.0, 4.0, 8.0)
DISPATCH_BATCH_SIZE = 10
OFFER_EXPIRY_SECONDS = 30
DISPATCH_DEADLINE_SECONDS = 120
GPS_FRESHNESS_SECONDS = 90
ACTIVE_ORDER_STATUSES = {
    OrderStatus.RIDER_ASSIGNED.value,
    OrderStatus.RIDER_ARRIVING.value,
    OrderStatus.PICKUP_VERIFIED.value,
    OrderStatus.IN_TRANSIT.value,
    OrderStatus.DELIVERY_ATTEMPTED.value,
}


def _coordinates(address: dict) -> tuple[float, float] | None:
    try:
        return float(address["latitude"]), float(address["longitude"])
    except (KeyError, TypeError, ValueError):
        return None


def _distance_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    lat1, lon1 = a
    lat2, lon2 = b
    earth_radius_m = 6_371_000
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    h = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return earth_radius_m * 2 * asin(sqrt(h)) / 1000


def rider_has_active_order(db: Session, rider_id: str) -> bool:
    return db.scalar(select(Order.id).where(Order.rider_id == rider_id, Order.status.in_(ACTIVE_ORDER_STATUSES)).limit(1)) is not None


def location_is_fresh(rider: RiderProfile, now: datetime) -> bool:
    return bool(rider.last_location_at and (now - rider.last_location_at).total_seconds() <= GPS_FRESHNESS_SECONDS)


def create_dispatch_offers(db: Session, order: Order, *, batch_number: int = 1) -> int:
    pickup = _coordinates(order.pickup_address or {})
    if not pickup:
        return 0
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    radius_km = DISPATCH_RADII_KM[min(max(batch_number - 1, 0), len(DISPATCH_RADII_KM) - 1)]
    candidates: list[tuple[float, RiderProfile]] = []
    riders = db.scalars(select(RiderProfile).where(RiderProfile.online.is_(True), RiderProfile.kyc_status == "approved")).all()
    for rider in riders:
        if rider.vehicle_type and rider.vehicle_type != order.vehicle_type:
            continue
        if not rider.location_ready or not location_is_fresh(rider, now) or rider_has_active_order(db, rider.id):
            continue
        if rider.last_latitude is None or rider.last_longitude is None:
            continue
        distance = _distance_km(pickup, (float(rider.last_latitude), float(rider.last_longitude)))
        if distance <= radius_km:
            candidates.append((distance, rider))
    candidates.sort(key=lambda item: (item[0], item[1].last_location_at or now, item[1].id))
    expiry = now + timedelta(seconds=OFFER_EXPIRY_SECONDS)
    created = 0
    for _, rider in candidates[:DISPATCH_BATCH_SIZE]:
        already = db.scalar(select(RiderOffer).where(RiderOffer.order_id == order.id, RiderOffer.rider_id == rider.id, RiderOffer.status == "offered"))
        if already:
            continue
        db.add(RiderOffer(order_id=order.id, rider_id=rider.id, expires_at=expiry, batch_number=batch_number))
        created += 1
    order.dispatch_batch = batch_number
    if order.dispatch_deadline_at is None:
        order.dispatch_deadline_at = now + timedelta(seconds=DISPATCH_DEADLINE_SECONDS)
    if created:
        db.add(OrderEvent(order_id=order.id, status=order.status, actor_id=None, event_metadata={"source": "dispatch", "batch": batch_number, "radius_km": radius_km, "offers": created}))
    return created


def close_competing_offers(db: Session, order_id: str, winner_offer_id: str) -> None:
    offers = db.scalars(select(RiderOffer).where(RiderOffer.order_id == order_id, RiderOffer.id != winner_offer_id, RiderOffer.status == "offered").with_for_update()).all()
    for offer in offers:
        offer.status = "closed"
        offer.closed_reason = "order_assigned"


def retry_open_dispatches(db: Session) -> int:
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    orders = db.scalars(select(Order).where(Order.status == OrderStatus.SEARCHING_RIDER.value)).all()
    changed = 0
    for order in orders:
        offers = db.scalars(select(RiderOffer).where(RiderOffer.order_id == order.id, RiderOffer.status == "offered")).all()
        for offer in offers:
            if offer.expires_at < now:
                offer.status = "expired"
                offer.closed_reason = "timeout"
        active_offers = [offer for offer in offers if offer.status == "offered" and offer.expires_at >= now]
        if active_offers:
            continue
        if order.dispatch_deadline_at and order.dispatch_deadline_at <= now:
            order.status = OrderStatus.NO_RIDER_FOUND.value
            db.add(OrderEvent(order_id=order.id, status=order.status, actor_id=None, event_metadata={"source": "dispatch", "reason": "deadline_expired"}))
            changed += 1
            continue
        next_batch = (order.dispatch_batch or 1) + 1
        if next_batch <= 3:
            create_dispatch_offers(db, order, batch_number=next_batch)
            changed += 1
    return changed
