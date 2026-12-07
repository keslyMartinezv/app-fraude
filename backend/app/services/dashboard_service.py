from __future__ import annotations
from datetime import datetime, timedelta, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.transaction import Transaction
from app.models.model_version import ModelVersion
from app.repositories.model_repo import ModelRepository


class DashboardService:
    def __init__(self, db: Session):
        self.db = db
        self.model_repo = ModelRepository(db)

    def summary(self) -> dict:
        total = self.db.query(Transaction).count()
        approved = self.db.query(Transaction).filter(Transaction.status == "approved").count()
        suspicious = self.db.query(Transaction).filter(Transaction.status == "suspicious").count()
        fraudulent = self.db.query(Transaction).filter(Transaction.status == "fraudulent").count()
        risk_percentage = (suspicious + fraudulent) / total * 100 if total else 0.0

        active = self.model_repo.get_active()
        model_metrics = None
        if active:
            model_metrics = {
                "precision": float(active.precision) if active.precision is not None else None,
                "recall": float(active.recall) if active.recall is not None else None,
                "accuracy": float(active.accuracy) if active.accuracy is not None else None,
                "f1_score": float(active.f1_score) if active.f1_score is not None else None,
                "false_positive_rate": float(active.false_positive_rate) if active.false_positive_rate is not None else None,
            }
        return {
            "total_transactions": total,
            "approved": approved,
            "suspicious": suspicious,
            "fraudulent": fraudulent,
            "risk_percentage": risk_percentage,
            "model_metrics": model_metrics,
        }

    def trends(self, days: int = 30) -> dict:
        labels = []
        approved = []
        suspicious = []
        fraudulent = []
        today = datetime.now(timezone.utc).date()
        for i in range(days - 1, -1, -1):
            d = today - timedelta(days=i)
            labels.append(d.isoformat())
            start = datetime(d.year, d.month, d.day, tzinfo=timezone.utc)
            end = start + timedelta(days=1)
            q = self.db.query(Transaction).filter(Transaction.transaction_date >= start, Transaction.transaction_date < end)
            approved.append(q.filter(Transaction.status == "approved").count())
            suspicious.append(q.filter(Transaction.status == "suspicious").count())
            fraudulent.append(q.filter(Transaction.status == "fraudulent").count())
        return {"labels": labels, "approved": approved, "suspicious": suspicious, "fraudulent": fraudulent}
