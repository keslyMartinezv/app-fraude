from __future__ import annotations
from sqlalchemy.orm import Session
from app.models.alert import Alert
from app.repositories.alert_repo import AlertRepository
from app.services.audit_service import AuditService
from app.schemas.alert import AlertUpdate


class AlertService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AlertRepository(db)

    def list(self, page=1, size=20, status=None, severity=None):
        items, total = self.repo.list(page, size, status, severity)
        return {"items": items, "total": total, "page": page, "size": size}

    def get(self, alert_id) -> Alert | None:
        return self.repo.get_by_id(alert_id)

    def update(self, alert_id, data: AlertUpdate) -> Alert:
        alert = self.repo.get_by_id(alert_id)
        if not alert:
            raise ValueError("Alert not found")
        if data.status is not None:
            alert.status = data.status
        if data.assigned_to is not None:
            alert.assigned_to = data.assigned_to
        if data.notes is not None:
            alert.description = (alert.description or "") + f"\nNotes: {data.notes}"
        updated = self.repo.update(alert)
        try:
            AuditService(self.db).log(action="alert.updated", entity_type="alert", entity_id=updated.id, details={"status": updated.status})
        except Exception:
            pass
        return updated

    def for_transaction(self, transaction_id) -> list[Alert]:
        return self.repo.for_transaction(transaction_id)
