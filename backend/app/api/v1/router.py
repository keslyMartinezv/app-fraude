from __future__ import annotations
from fastapi import APIRouter

from app.api.v1 import auth, users, transactions, fraud, alerts, dashboard, ml, audit

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(transactions.router, prefix="/transactions", tags=["transactions"])
api_router.include_router(fraud.router, prefix="/fraud", tags=["fraud"])
api_router.include_router(alerts.router, prefix="/alerts", tags=["alerts"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(ml.router, prefix="/ml", tags=["ml"])
api_router.include_router(audit.router, prefix="/audit-logs", tags=["audit"])
