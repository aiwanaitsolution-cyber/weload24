from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.routers import admin, auth, calls, dispatch, geo, health, kyc, me, notifications, orders, payments, realtime, support

settings = get_settings()
app = FastAPI(title=settings.app_name, version="0.1.0", docs_url="/docs" if settings.app_env != "production" else None)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(health.router, prefix="/api/v1")
app.include_router(auth.router, prefix="/api/v1")
app.include_router(me.router, prefix="/api/v1")
app.include_router(kyc.router, prefix="/api/v1")
app.include_router(orders.router, prefix="/api/v1")
app.include_router(support.router, prefix="/api/v1")
app.include_router(admin.router, prefix="/api/v1")
app.include_router(payments.router, prefix="/api/v1")
app.include_router(geo.router, prefix="/api/v1")
app.include_router(calls.router, prefix="/api/v1")
app.include_router(dispatch.router, prefix="/api/v1")
app.include_router(notifications.router, prefix="/api/v1")
app.add_api_websocket_route("/api/v1/ws/orders/{order_id}", realtime.order_tracking_socket)
