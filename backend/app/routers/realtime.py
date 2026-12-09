import asyncio
import json

from fastapi import WebSocket, WebSocketDisconnect
from sqlalchemy import select

from app.core.security import decode_access_token
from app.db import SessionLocal
from app.models import Order, OrderEvent
from app.core.config import get_settings
import redis.asyncio as aioredis


async def order_tracking_socket(websocket: WebSocket, order_id: str) -> None:
    await websocket.accept()
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4401)
        return
    try:
        claims = decode_access_token(token)
    except ValueError:
        await websocket.close(code=4401)
        return
    try:
        redis_client = aioredis.from_url(get_settings().redis_url, decode_responses=True)
        pubsub = redis_client.pubsub()
        await pubsub.subscribe(f"order:{order_id}")
        while True:
            with SessionLocal() as db:
                order = db.get(Order, order_id)
                if not order or (claims.get("role") != "rider" and order.customer_id != claims.get("sub")):
                    await websocket.close(code=4404)
                    return
                events = db.scalars(select(OrderEvent).where(OrderEvent.order_id == order_id).order_by(OrderEvent.created_at.asc())).all()
                payload = {"order_id": order.id, "status": order.status, "events": [{"status": event.status, "created_at": event.created_at.isoformat(), "metadata": event.event_metadata} for event in events]}
            await websocket.send_text(json.dumps(payload))
            message = await pubsub.get_message(ignore_subscribe_messages=True, timeout=2)
            if message and message.get("data"):
                await websocket.send_text(str(message["data"]))
        await pubsub.unsubscribe(f"order:{order_id}")
        await redis_client.close()
    except WebSocketDisconnect:
        return
