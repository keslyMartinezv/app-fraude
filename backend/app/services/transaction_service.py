from __future__ import annotations
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy.orm import Session
from app.services.audit_service import AuditService

from app.models.transaction import Transaction
from app.models.fraud_analysis import FraudAnalysis
from app.repositories.transaction_repo import TransactionRepository
from app.repositories.fraud_repo import FraudRepository
from app.schemas.transaction import TransactionCreate
from app.ml.features import build_features


class TransactionService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = TransactionRepository(db)
        self.fraud_repo = FraudRepository(db)

    def create(self, data: TransactionCreate) -> Transaction:
        tx = Transaction(
            external_transaction_id=data.external_transaction_id,
            customer_id=data.customer_id,
            amount=data.amount,
            currency=data.currency,
            transaction_type=data.transaction_type,
            transaction_date=data.transaction_date,
            location=data.location,
            country=data.country,
            device_id=data.device_id,
            status="pending",
        )
        tx = self.repo.create(tx)
        # trigger analysis
        try:
            from app.services.fraud_service import FraudService
            FraudService(self.db).analyze_transaction(tx.id)
        except Exception:
            pass
        try:
            AuditService(self.db).log(action="transaction.created", entity_type="transaction", entity_id=tx.id, details={"external_id": tx.external_transaction_id, "amount": str(tx.amount)})
        except Exception:
            pass
        self.db.refresh(tx)
        return tx

    def get(self, tx_id) -> Transaction | None:
        return self.repo.get_by_id(tx_id)

    def list(self, page=1, size=20, status=None, risk_level=None, search=None):
        items, total = self.repo.list(page, size, status, risk_level, search)
        return {"items": items, "total": total, "page": page, "size": size}

    def detail(self, tx_id):
        tx = self.repo.get_by_id(tx_id)
        if not tx:
            return None
        analyses = self.fraud_repo.list_for_transaction(tx_id)
        from app.repositories.alert_repo import AlertRepository
        alerts = AlertRepository(self.db).for_transaction(tx_id)
        return tx, analyses, alerts

    def history(self, tx_id) -> list[FraudAnalysis]:
        return self.fraud_repo.list_for_transaction(tx_id)
