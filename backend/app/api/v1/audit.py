from __future__ import annotations
from fastapi import APIRouter, Depends, Query
from app.api.deps import get_audit_service
from app.core.security import get_current_user, require_role
from app.schemas.audit import AuditLogRead
from app.schemas.common import Page
from app.services.audit_service import AuditService

router = APIRouter()


@router.get("", response_model=Page[AuditLogRead])
def list_audit_logs(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100),
                    svc: AuditService = Depends(get_audit_service),
                    current_user=Depends(require_role("admin", "analyst"))):
    result = svc.list(page, size)
    return {"items": result["items"], "total": result["total"], "page": result["page"], "size": result["size"]}
