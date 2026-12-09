import httpx

from app.core.config import get_settings


class ExotelError(RuntimeError):
    pass


def request_call(customer_number: str, support_number: str) -> str:
    settings = get_settings()
    if not settings.exotel_sid or not settings.exotel_api_key or not settings.exotel_api_token:
        raise ExotelError("Exotel is not configured")
    response = httpx.post(f"https://api.exotel.com/v1/Accounts/{settings.exotel_sid}/Calls/connect", auth=(settings.exotel_api_key, settings.exotel_api_token), data={"From": customer_number, "To": support_number, "CallerId": support_number}, timeout=15)
    if response.status_code >= 400:
        raise ExotelError("Exotel call request failed")
    return response.text[:120]
