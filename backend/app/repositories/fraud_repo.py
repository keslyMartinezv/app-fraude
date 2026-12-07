from __future__ import annotations
import uuid
from sqlalchemy.orm import Session
from app.models.fraud_analysis import FraudAnalysis


class FraudRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, analysis_id) -> FraudAnalysis | None:
        return self.db.get(FraudAnalysis, uuid.UUID(str(analysis_id)) if not isinstance(analysis_id, uuid.UUID) else analysis_id)

    def list_for_transaction(self, transaction_id) -> list[FraudAnalysis]:
        return (self.db.query(FraudAnalysis)
                .filter(FraudAnalysis.transaction_id == transaction_id)
                .order_by(FraudAnalysis.created_at.desc()).all())

    def latest_for_transaction(self, transaction_id) -> FraudAnalysis | None:
        return (self.db.query(FraudAnalysis)
                .filter(FraudAnalysis.transaction_id == transaction_id)
                .order_by(FraudAnalysis.created_at.desc()).first())

    def create(self, analysis: FraudAnalysis) -> FraudAnalysis:
        self.db.add(analysis)
        self.db.commit()
        self.db.refresh(analysis)
        return analysis
