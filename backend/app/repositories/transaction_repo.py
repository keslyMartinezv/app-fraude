from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.models.transaction import Transaction


class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, tx_id) -> Transaction | None:
        return self.db.get(Transaction, uuid.UUID(str(tx_id)) if not isinstance(tx_id, uuid.UUID) else tx_id)

    def get_by_external_id(self, ext_id: str) -> Transaction | None:
        return self.db.query(Transaction).filter(Transaction.external_transaction_id == ext_id).first()

    def list(self, page: int = 1, size: int = 20, status: str | None = None,
             risk_level: str | None = None, search: str | None = None):
        q = self.db.query(Transaction)
        if status:
            q = q.filter(Transaction.status == status)
        if search:
            q = q.filter(
                (Transaction.external_transaction_id.ilike(f"%{search}%")) |
                (Transaction.customer_id.ilike(f"%{search}%"))
            )
        total = q.count()
        items = q.order_by(Transaction.created_at.desc()).offset((page - 1) * size).limit(size).all()
        return items, total

    def create(self, tx: Transaction) -> Transaction:
        self.db.add(tx)
        self.db.commit()
        self.db.refresh(tx)
        return tx

    def update(self, tx: Transaction) -> Transaction:
        self.db.commit()
        self.db.refresh(tx)
        return tx

    def recent_for_customer(self, customer_id: str, limit: int = 50) -> list[Transaction]:
        return (self.db.query(Transaction)
                .filter(Transaction.customer_id == customer_id)
                .order_by(Transaction.transaction_date.desc())
                .limit(limit).all())