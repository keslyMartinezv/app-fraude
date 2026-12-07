from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Query
from uuid import UUID
from app.api.deps import get_alert_service
from app.core.security import get_current_user
from app.schemas.alert import AlertRead, AlertUpdate
from app.schemas.common import Page
from app.services.alert_service import AlertService

router = APIRouter()


@router.get("", response_model=Page[AlertRead])
def list_alerts(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
                status: str | None = None, severity: str | None = None,
                svc: AlertService = Depends(get_alert_service),
                current_user=Depends(get_current_user)):
    result = svc.list(page, size, status, severity)
    return {"items": result["items"], "total": result["total"], "page": result["page"], "size": result["size"]}


@router.get("/transaction/{transaction_id}", response_model=list[AlertRead])
def alerts_for_transaction(transaction_id: UUID,
                          svc: AlertService = Depends(get_alert_service),
                          current_user=Depends(get_current_user)):
    return svc.for_transaction(transaction_id)


@router.get("/{alert_id}", response_model=AlertRead)
def get_alert(alert_id: UUID, svc: AlertService = Depends(get_alert_service),
              current_user=Depends(get_current_user)):
    alert = svc.get(alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


@router.put("/{alert_id}", response_model=AlertRead)
def update_alert(alert_id: UUID, payload: AlertUpdate,
                 svc: AlertService = Depends(get_alert_service),
                 current_user=Depends(get_current_user)):
    try:
        alert = svc.update(alert_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return alert
