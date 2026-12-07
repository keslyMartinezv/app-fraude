from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.models.alert import Alert


class AlertRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, alert_id) -> Alert | None:
        return self.db.get(Alert, uuid.UUID(str(alert_id)) if not isinstance(alert_id, uuid.UUID) else alert_id)

    def list(self, page: int = 1, size: int = 20, status: str | None = None, severity: str | None = None):
        q = self.db.query(Alert)
        if status:
            q = q.filter(Alert.status == status)
        if severity:
            q = q.filter(Alert.severity == severity)
        total = q.count()
        items = q.order_by(Alert.created_at.desc()).offset((page - 1) * size).limit(size).all()
        return items, total

    def for_transaction(self, transaction_id) -> list[Alert]:
        return (self.db.query(Alert)
                .filter(Alert.transaction_id == transaction_id)
                .order_by(Alert.created_at.desc()).all())

    def create(self, alert: Alert) -> Alert:
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def update(self, alert: Alert) -> Alert:
        self.db.commit()
        self.db.refresh(alert)
        return alert