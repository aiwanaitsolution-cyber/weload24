from __future__ import annotations

import razorpay

from app.core.config import get_settings


class PaymentProviderError(RuntimeError):
    pass


def client() -> razorpay.Client:
    settings = get_settings()
    if not settings.razorpay_key_id or not settings.razorpay_key_secret:
        raise PaymentProviderError("Razorpay is not configured")
    return razorpay.Client(auth=(settings.razorpay_key_id, settings.razorpay_key_secret))


def create_order(amount_paise: int, receipt: str) -> dict:
    try:
        return client().order.create({"amount": amount_paise, "currency": "INR", "receipt": receipt, "payment_capture": 1})
    except Exception as exc:
        raise PaymentProviderError("Razorpay order creation failed") from exc


def verify_signature(payload: dict[str, str]) -> None:
    try:
        client().utility.verify_payment_signature(payload)
    except Exception as exc:
        raise PaymentProviderError("Invalid Razorpay payment signature") from exc


def create_refund(provider_payment_id: str, amount_paise: int) -> dict:
    try:
        return client().payment.refund(provider_payment_id, {"amount": amount_paise})
    except Exception as exc:
        raise PaymentProviderError("Razorpay refund failed") from exc
