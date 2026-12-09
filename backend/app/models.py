from datetime import datetime
from decimal import Decimal
from enum import StrEnum
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, JSON, Numeric, String, Text, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


class UserRole(StrEnum):
    CUSTOMER = "customer"
    RIDER = "rider"
    ADMIN = "admin"


class OtpPurpose(StrEnum):
    LOGIN = "login"
    KYC_PHONE = "kyc_phone"
    KYC_EMAIL = "kyc_email"


class KycStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    CORRECTION_REQUIRED = "correction_required"
    APPROVED = "approved"
    REJECTED = "rejected"
    SUSPENDED = "suspended"


class OrderStatus(StrEnum):
    DRAFT = "draft"
    QUOTED = "quoted"
    PAYMENT_PENDING = "payment_pending"
    CONFIRMED = "confirmed"
    SEARCHING_RIDER = "searching_rider"
    NO_RIDER_FOUND = "no_rider_found"
    RIDER_ASSIGNED = "rider_assigned"
    RIDER_ARRIVING = "rider_arriving"
    PICKUP_VERIFIED = "pickup_verified"
    IN_TRANSIT = "in_transit"
    DELIVERY_ATTEMPTED = "delivery_attempted"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"
    FAILED_DELIVERY = "failed_delivery"
    RETURN_REQUESTED = "return_requested"
    RETURNED = "returned"
    REFUNDED = "refunded"


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)


class User(TimestampMixin, Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    phone: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    name: Mapped[str | None] = mapped_column(String(160), nullable=True)
    role: Mapped[str] = mapped_column(String(32), default=UserRole.CUSTOMER.value)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    push_token: Mapped[str | None] = mapped_column(String(255), nullable=True)


class OtpRequest(TimestampMixin, Base):
    __tablename__ = "otp_requests"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    phone: Mapped[str] = mapped_column(String(20), index=True)
    purpose: Mapped[str] = mapped_column(String(32), default=OtpPurpose.LOGIN.value)
    provider_request_id: Mapped[str] = mapped_column(String(120), index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class RiderProfile(TimestampMixin, Base):
    __tablename__ = "rider_profiles"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), unique=True, index=True)
    city: Mapped[str] = mapped_column(String(80), default="Noida")
    online: Mapped[bool] = mapped_column(Boolean, default=False)
    location_ready: Mapped[bool] = mapped_column(Boolean, default=False)
    kyc_status: Mapped[str] = mapped_column(String(40), default=KycStatus.DRAFT.value)
    vehicle_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    last_location_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_location_captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_latitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    last_longitude: Mapped[Decimal | None] = mapped_column(Numeric(10, 7), nullable=True)
    location_sequence: Mapped[int] = mapped_column(Integer, default=0)


class RiderKycCase(TimestampMixin, Base):
    __tablename__ = "rider_kyc_cases"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    status: Mapped[str] = mapped_column(String(40), default=KycStatus.DRAFT.value, index=True)
    aadhaar_last4: Mapped[str | None] = mapped_column(String(4), nullable=True)
    pan_masked: Mapped[str | None] = mapped_column(String(16), nullable=True)
    dl_number: Mapped[str | None] = mapped_column(String(40), nullable=True)
    rejection_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    reviewer_id: Mapped[str | None] = mapped_column(String(36), nullable=True)


class KycDocument(TimestampMixin, Base):
    __tablename__ = "kyc_documents"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    case_id: Mapped[str] = mapped_column(ForeignKey("rider_kyc_cases.id"), index=True)
    document_type: Mapped[str] = mapped_column(String(40))
    object_key: Mapped[str] = mapped_column(String(500))
    mime_type: Mapped[str] = mapped_column(String(120))
    status: Mapped[str] = mapped_column(String(40), default="uploaded")


class ServiceZone(TimestampMixin, Base):
    __tablename__ = "service_zones"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String(120), unique=True)
    city: Mapped[str] = mapped_column(String(80), default="Noida")
    pincodes: Mapped[list] = mapped_column(JSON, default=list)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class PricingRule(TimestampMixin, Base):
    __tablename__ = "pricing_rules"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    vehicle_type: Mapped[str] = mapped_column(String(32), index=True)
    zone_id: Mapped[str | None] = mapped_column(ForeignKey("service_zones.id"), nullable=True)
    base_fare: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    per_km: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    max_weight_kg: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    cancellation_fee: Mapped[Decimal] = mapped_column(Numeric(12, 2), default=0)
    cod_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class Order(TimestampMixin, Base):
    __tablename__ = "orders"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    customer_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    rider_id: Mapped[str | None] = mapped_column(ForeignKey("rider_profiles.id"), nullable=True, index=True)
    status: Mapped[str] = mapped_column(String(40), default=OrderStatus.DRAFT.value, index=True)
    pickup_address: Mapped[dict] = mapped_column(JSON)
    drop_address: Mapped[dict] = mapped_column(JSON)
    vehicle_type: Mapped[str] = mapped_column(String(32))
    estimated_fare: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    payment_method: Mapped[str] = mapped_column(String(20), default="online")
    idempotency_key: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    dispatch_deadline_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    dispatch_batch: Mapped[int] = mapped_column(Integer, default=1)
    cancellation_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    failure_reason: Mapped[str | None] = mapped_column(Text, nullable=True)
    return_reason: Mapped[str | None] = mapped_column(Text, nullable=True)


class OrderParcel(TimestampMixin, Base):
    __tablename__ = "order_parcels"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True)
    category: Mapped[str] = mapped_column(String(80))
    weight_kg: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    dimensions_cm: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    fragile: Mapped[bool] = mapped_column(Boolean, default=False)


class OrderEvent(TimestampMixin, Base):
    __tablename__ = "order_events"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True)
    status: Mapped[str] = mapped_column(String(40))
    actor_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    event_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)


class Payment(TimestampMixin, Base):
    __tablename__ = "payments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    provider_order_id: Mapped[str | None] = mapped_column(String(120), unique=True, nullable=True)
    provider_payment_id: Mapped[str | None] = mapped_column(String(120), unique=True, nullable=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    method: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(32), default="pending", index=True)
    provider_payload: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    cod_collected_amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    cod_collected_by: Mapped[str | None] = mapped_column(String(36), nullable=True)
    cod_collected_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cod_remittance_status: Mapped[str | None] = mapped_column(String(24), nullable=True)


class RiderLocation(TimestampMixin, Base):
    __tablename__ = "rider_locations"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    latitude: Mapped[Decimal] = mapped_column(Numeric(10, 7))
    longitude: Mapped[Decimal] = mapped_column(Numeric(10, 7))
    captured_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    client_sequence: Mapped[int] = mapped_column(Integer, default=0)


class RiderOffer(TimestampMixin, Base):
    __tablename__ = "rider_offers"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True)
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="offered")
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    batch_number: Mapped[int] = mapped_column(Integer, default=1)
    closed_reason: Mapped[str | None] = mapped_column(String(40), nullable=True)
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    accept_idempotency_key: Mapped[str | None] = mapped_column(String(100), nullable=True)


class OrderAssignment(TimestampMixin, Base):
    __tablename__ = "order_assignments"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    status: Mapped[str] = mapped_column(String(20), default="active")


class PickupVerification(TimestampMixin, Base):
    __tablename__ = "pickup_verifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    verified_by: Mapped[str] = mapped_column(String(36))
    method: Mapped[str] = mapped_column(String(24), default="otp")
    proof_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    verified_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class DeliveryVerification(TimestampMixin, Base):
    __tablename__ = "delivery_verifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    verified_by: Mapped[str] = mapped_column(String(36))
    method: Mapped[str] = mapped_column(String(24), default="otp")
    proof_object_key: Mapped[str | None] = mapped_column(String(500), nullable=True)
    verified_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), nullable=False)


class DeliveryProof(TimestampMixin, Base):
    __tablename__ = "delivery_proofs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), index=True)
    proof_type: Mapped[str] = mapped_column(String(32))
    object_key: Mapped[str] = mapped_column(String(500))
    uploaded_by: Mapped[str] = mapped_column(String(36))


class CallRequest(TimestampMixin, Base):
    __tablename__ = "call_requests"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    order_id: Mapped[str | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="requested")
    provider_call_id: Mapped[str | None] = mapped_column(String(120), nullable=True)


class RiderEarning(TimestampMixin, Base):
    __tablename__ = "rider_earnings"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    order_id: Mapped[str] = mapped_column(ForeignKey("orders.id"), unique=True, index=True)
    gross_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    commission_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2))
    net_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[str] = mapped_column(String(24), default="pending")


class Payout(TimestampMixin, Base):
    __tablename__ = "payouts"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    rider_id: Mapped[str] = mapped_column(ForeignKey("rider_profiles.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    week_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="queued")
    provider_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)


class Refund(TimestampMixin, Base):
    __tablename__ = "refunds"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    payment_id: Mapped[str] = mapped_column(ForeignKey("payments.id"), index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    reason: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(24), default="pending")
    provider_reference: Mapped[str | None] = mapped_column(String(120), nullable=True)


class Notification(TimestampMixin, Base):
    __tablename__ = "notifications"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(180))
    body: Mapped[str] = mapped_column(Text)
    kind: Mapped[str] = mapped_column(String(40), default="system")
    read_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)


class SupportTicket(TimestampMixin, Base):
    __tablename__ = "support_tickets"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    requester_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    order_id: Mapped[str | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    subject: Mapped[str] = mapped_column(String(180))
    status: Mapped[str] = mapped_column(String(32), default="open")
    priority: Mapped[str] = mapped_column(String(20), default="normal")


class SupportMessage(TimestampMixin, Base):
    __tablename__ = "support_messages"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    ticket_id: Mapped[str] = mapped_column(ForeignKey("support_tickets.id"), index=True)
    sender_id: Mapped[str] = mapped_column(ForeignKey("users.id"))
    body: Mapped[str] = mapped_column(Text)


class AdminUser(TimestampMixin, Base):
    __tablename__ = "admin_users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    totp_secret_encrypted: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class AuditLog(TimestampMixin, Base):
    __tablename__ = "audit_logs"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    admin_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    action: Mapped[str] = mapped_column(String(120))
    entity_type: Mapped[str] = mapped_column(String(80))
    entity_id: Mapped[str] = mapped_column(String(36))
    before_value: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    after_value: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)
