from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.models.audit_log import AuditLog
from app.repositories.audit_repo import AuditRepository


class AuditService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = AuditRepository(db)

    def list(self, page=1, size=20):
        items, total = self.repo.list(page, size)
        return {"items": items, "total": total, "page": page, "size": size}

    def log(self, user_id=None, action="", entity_type=None, entity_id=None, details=None) -> AuditLog:
        log = AuditLog(
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            details=details,
        )
        return self.repo.create(log)
