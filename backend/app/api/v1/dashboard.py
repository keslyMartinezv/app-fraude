from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from app.api.deps import get_dashboard_service
from app.core.security import get_current_user
from app.schemas.dashboard import DashboardSummary, DashboardTrends
from app.services.dashboard_service import DashboardService

router = APIRouter()


@router.get("/summary", response_model=DashboardSummary)
def summary(svc: DashboardService = Depends(get_dashboard_service),
            current_user=Depends(get_current_user)):
    return svc.summary()


@router.get("/trends", response_model=DashboardTrends)
def trends(days: int = Query(30, ge=1, le=365),
           svc: DashboardService = Depends(get_dashboard_service),
           current_user=Depends(get_current_user)):
    return svc.trends(days)
