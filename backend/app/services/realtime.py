import json

import redis

from app.core.config import get_settings


def publish_order_event(order_id: str, payload: dict) -> None:
    try:
        client = redis.Redis.from_url(get_settings().redis_url, decode_responses=True)
        client.publish(f"order:{order_id}", json.dumps(payload, default=str))
        client.close()
    except Exception:
        # Redis outages must not roll back committed order state.
        return
