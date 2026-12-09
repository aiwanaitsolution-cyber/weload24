from math import asin, cos, radians, sin, sqrt
from typing import Any
from urllib.parse import quote

import httpx

from app.core.config import get_settings


class MapsError(RuntimeError):
    pass


def _key() -> str:
    key = get_settings().google_maps_api_key
    if not key:
        raise MapsError("Google Maps is not configured")
    return key


_DEMO_PLACES = {
    "sector 62, noida": (28.6271, 77.3725),
    "sector 18, noida": (28.5687, 77.3219),
    "noida": (28.5355, 77.3910),
    "delhi": (28.6139, 77.2090),
    "gurugram": (28.4595, 77.0266),
}


def _demo_location(address: str) -> tuple[float, float]:
    normalized = address.strip().lower()
    for place, location in _DEMO_PLACES.items():
        if place in normalized:
            return location
    # Stable Noida fallback keeps local quote/route testing deterministic.
    return _DEMO_PLACES["noida"]


def _demo_geocode(address: str) -> dict[str, Any]:
    latitude, longitude = _demo_location(address)
    return {
        "formatted_address": address,
        "latitude": latitude,
        "longitude": longitude,
        "place_id": f"demo-{abs(hash(address.lower()))}",
        "source": "demo",
    }


def _demo_distance(origin: str, destination: str) -> int:
    lat1, lon1 = _demo_location(origin)
    lat2, lon2 = _demo_location(destination)
    earth_radius_m = 6_371_000
    d_lat = radians(lat2 - lat1)
    d_lon = radians(lon2 - lon1)
    a = sin(d_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(d_lon / 2) ** 2
    return max(1, int(earth_radius_m * 2 * asin(sqrt(a))))


def geocode(address: str) -> dict[str, Any]:
    settings = get_settings()
    if settings.maps_mode.lower() == "demo" and not settings.google_maps_api_key:
        return _demo_geocode(address)
    response = httpx.get(
        f"https://geocode.googleapis.com/v4/geocode/address/{quote(address, safe='')}",
        params={"regionCode": "IN"},
        headers={"X-Goog-Api-Key": _key()},
        timeout=15,
    )
    data = response.json()
    if response.status_code >= 400 or not data.get("results"):
        raise MapsError(data.get("error", {}).get("message", "Address could not be geocoded"))
    result = data["results"][0]
    location = result["location"]
    return {"formatted_address": result.get("formattedAddress", address), "latitude": location["latitude"], "longitude": location["longitude"], "place_id": result.get("placeId"), "source": "google"}


def distance_meters(origin: str, destination: str) -> int:
    settings = get_settings()
    if settings.maps_mode.lower() == "demo" and not settings.google_maps_api_key:
        return _demo_distance(origin, destination)
    response = httpx.post(
        "https://routes.googleapis.com/directions/v2:computeRoutes",
        headers={"X-Goog-Api-Key": _key(), "X-Goog-FieldMask": "routes.distanceMeters,routes.duration"},
        json={"origin": {"address": origin}, "destination": {"address": destination}, "travelMode": "DRIVE", "routingPreference": "TRAFFIC_AWARE"},
        timeout=15,
    )
    data = response.json()
    if response.status_code >= 400 or not data.get("routes"):
        raise MapsError(data.get("error", {}).get("message", "Route distance could not be calculated"))
    return int(data["routes"][0]["distanceMeters"])
