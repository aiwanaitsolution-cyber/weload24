from fastapi import APIRouter, HTTPException

from app.schemas import QuoteRequest
from app.services.maps import MapsError, distance_meters, geocode

router = APIRouter(prefix="/geo", tags=["geo"])


@router.post("/geocode")
def geocode_address(payload: dict[str, str]) -> dict:
    try:
        return geocode(payload["address"])
    except (KeyError, MapsError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.post("/distance")
def route_distance(payload: dict[str, str]) -> dict[str, int]:
    try:
        return {"distance_meters": distance_meters(payload["origin"], payload["destination"])}
    except (KeyError, MapsError) as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
