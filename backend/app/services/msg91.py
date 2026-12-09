from __future__ import annotations

from typing import Any

import httpx

from app.core.config import get_settings


class Msg91Error(RuntimeError):
    pass


def normalize_mobile(phone: str) -> str:
    digits = "".join(ch for ch in phone if ch.isdigit())
    if len(digits) == 10:
        return f"91{digits}"
    if digits.startswith("00"):
        return digits[2:]
    return digits


def _settings_or_fail() -> tuple[str, str]:
    settings = get_settings()
    if not settings.msg91_auth_key or not settings.msg91_template_id:
        raise Msg91Error("MSG91 OTP provider is not configured")
    return settings.msg91_auth_key, settings.msg91_template_id


def send_otp(phone: str) -> str:
    authkey, template_id = _settings_or_fail()
    response = httpx.post(
        "https://control.msg91.com/api/v5/otp",
        params={"template_id": template_id, "mobile": normalize_mobile(phone), "otp_length": "6", "otp_expiry": "10"},
        headers={"authkey": authkey, "content-type": "application/json"},
        json={},
        timeout=15,
    )
    data: Any = response.json()
    if response.status_code >= 400 or data.get("type") != "success" or not data.get("request_id"):
        raise Msg91Error(str(data.get("message") or data.get("detail") or "MSG91 rejected OTP request"))
    return str(data["request_id"])


def verify_otp(phone: str, otp: str) -> bool:
    authkey, _ = _settings_or_fail()
    response = httpx.get(
        "https://control.msg91.com/api/v5/otp/verify",
        params={"mobile": normalize_mobile(phone), "otp": otp},
        headers={"authkey": authkey},
        timeout=15,
    )
    data: Any = response.json()
    if response.status_code >= 400:
        raise Msg91Error(str(data.get("message") or "MSG91 OTP verification failed"))
    return str(data.get("type", "")).lower() == "success" or str(data.get("message", "")).lower() in {"otp verified", "success"}
