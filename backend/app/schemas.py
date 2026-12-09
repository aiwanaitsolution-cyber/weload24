from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    phone: str
    email: str | None = None
    name: str | None = None
    role: str


class SendOtpRequest(BaseModel):
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")
    role: Literal["customer", "rider"] = "customer"


class VerifyOtpRequest(SendOtpRequest):
    otp: str = Field(min_length=4, max_length=8)
    request_id: str | None = Field(default=None, max_length=120)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class KycSubmitRequest(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    email: str
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")
    aadhaar_last4: str = Field(pattern=r"^[0-9]{4}$")
    pan: str = Field(min_length=8, max_length=16)
    dl_number: str = Field(min_length=4, max_length=40)
    emergency_contacts: list[dict[str, Any]] = Field(min_length=2, max_length=2)


class KycStatusOut(BaseModel):
    id: str
    status: str
    rejection_reason: str | None = None
    documents: list[dict[str, Any]] = []


class KycPresignRequest(BaseModel):
    document_type: Literal["aadhaar_front", "aadhaar_back", "pan_front", "pan_back", "driving_license"]
    mime_type: Literal["image/jpeg", "image/png", "application/pdf"]


class KycPresignOut(BaseModel):
    document_type: str
    object_key: str
    upload_url: str
    expires_in: int = 900


class KycDocumentComplete(BaseModel):
    document_type: str
    object_key: str = Field(min_length=10, max_length=500)
    mime_type: str


class QuoteRequest(BaseModel):
    pickup: dict[str, Any]
    drop: dict[str, Any]
    vehicle_type: Literal["2-wheeler", "3-wheeler", "Pickup", "Truck"]
    category: str
    weight_kg: Decimal = Field(gt=0, le=1500)
    dimensions_cm: dict[str, Decimal] | None = None
    payment_method: Literal["online", "cod"] = "online"


class QuoteOut(BaseModel):
    quote_id: str
    vehicle_type: str
    amount: Decimal
    currency: str = "INR"
    expires_at: datetime


class OrderCreateRequest(QuoteRequest):
    quote_id: str
    idempotency_key: str = Field(min_length=16, max_length=100)


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    status: str
    vehicle_type: str
    estimated_fare: Decimal
    payment_method: str
    created_at: datetime
    rider_id: str | None = None


class PaymentCreateRequest(BaseModel):
    order_id: str
    method: Literal["online", "cod"]
    idempotency_key: str | None = Field(default=None, min_length=8, max_length=100)


class PaymentOut(BaseModel):
    payment_id: str
    status: str
    method: str
    provider_order_id: str | None = None
    amount: Decimal


class PaymentVerifyRequest(BaseModel):
    payment_id: str
    razorpay_order_id: str
    razorpay_payment_id: str
    razorpay_signature: str


class CallRequestCreate(BaseModel):
    order_id: str | None = None


class RiderLocationUpdate(BaseModel):
    latitude: Decimal = Field(ge=-90, le=90)
    longitude: Decimal = Field(ge=-180, le=180)
    captured_at: datetime | None = None
    client_sequence: int = Field(default=0, ge=0)


class RiderAvailabilityRequest(BaseModel):
    online: bool


class RiderTaskOut(BaseModel):
    offer_id: str
    order_id: str
    status: str
    vehicle_type: str
    estimated_fare: Decimal
    pickup: dict[str, Any]
    drop_area: str | None = None
    receiver_name: str | None = None
    receiver_phone_masked: str | None = None
    category: str | None = None
    weight_kg: Decimal | None = None
    expires_at: datetime
    batch_number: int


class OfferAcceptRequest(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)


class OrderMutationRequest(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)
    otp: str | None = Field(default=None, min_length=4, max_length=8)
    reason: str | None = Field(default=None, max_length=500)
    proof_object_key: str | None = Field(default=None, max_length=500)


class SupportTicketCreate(BaseModel):
    subject: str = Field(min_length=3, max_length=180)
    message: str = Field(min_length=1, max_length=5000)
    order_id: str | None = None


class AdminLoginRequest(BaseModel):
    email: str
    password: str = Field(min_length=8, max_length=200)
    totp_code: str | None = Field(default=None, min_length=6, max_length=8)


class AdminAuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    requires_2fa: bool = False


class AdminTwoFactorSetup(BaseModel):
    secret: str
    otpauth_url: str


class AdminTwoFactorVerify(BaseModel):
    code: str = Field(pattern=r"^[0-9]{6}$")


class RefundCreateRequest(BaseModel):
    amount: Decimal | None = None
    reason: str = Field(min_length=3, max_length=500)


class PayoutBatchRequest(BaseModel):
    week_start: datetime


class PushTokenRequest(BaseModel):
    token: str = Field(min_length=10, max_length=255)
