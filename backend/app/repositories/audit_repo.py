from __future__ import annotations
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog


class AuditRepository:
    def __init__(self, db: Session):
        self.db = db

    def list(self, page: int = 1, size: int = 20):
        q = self.db.query(AuditLog)
        total = q.count()
        items = q.order_by(AuditLog.created_at.desc()).offset((page - 1) * size).limit(size).all()
        return items, total

    def create(self, log: AuditLog) -> AuditLog:
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log
