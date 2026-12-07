from __future__ import annotations
import time
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.transaction import Transaction
from app.models.fraud_analysis import FraudAnalysis
from app.models.alert import Alert
from app.models.model_version import ModelVersion
from app.repositories.transaction_repo import TransactionRepository
from app.repositories.fraud_repo import FraudRepository
from app.repositories.alert_repo import AlertRepository
from app.repositories.model_repo import ModelRepository
from app.ml.inference import ensure_model, predict
from app.ml.features import build_features
from app.services.audit_service import AuditService


class FraudService:
    def __init__(self, db: Session):
        self.db = db
        self.tx_repo = TransactionRepository(db)
        self.fraud_repo = FraudRepository(db)
        self.alert_repo = AlertRepository(db)
        self.model_repo = ModelRepository(db)

    def _ensure_model_version(self) -> ModelVersion:
        active = self.model_repo.get_active()
        if active:
            return active
        # load artifact and register
        cached = ensure_model()
        art = cached["artifact"]
        mv = ModelVersion(
            model_name=art["model_name"],
            version=art["version"],
            algorithm=art["algorithm"],
            precision=art["metrics"]["precision"],
            recall=art["metrics"]["recall"],
            accuracy=art["metrics"]["accuracy"],
            f1_score=art["metrics"]["f1_score"],
            false_positive_rate=art["metrics"]["false_positive_rate"],
            training_date=datetime.now(timezone.utc),
            model_path=cached["path"],
            is_active=True,
        )
        return self.model_repo.create_version(mv)

    def analyze_transaction(self, transaction_id) -> FraudAnalysis:
        tx = self.tx_repo.get_by_id(transaction_id)
        if not tx:
            raise ValueError("Transaction not found")

        history = self.tx_repo.recent_for_customer(tx.customer_id, 50)
        history = [t for t in history if t.id != tx.id]
        features = build_features(tx, history)

        mv = self._ensure_model_version()

        start = time.time()
        result = predict(features)
        processing_ms = int((time.time() - start) * 1000)

        risk_score = float(result["risk_score"])
        prediction = result["prediction"]
        risk_level = result["risk_level"]

        if risk_level in ("approved", "suspicious", "fraudulent"):
            tx.status = risk_level
        elif risk_score >= settings.RISK_THRESHOLD_FRAUDULENT:
            tx.status = "fraudulent"
        elif risk_score >= settings.RISK_THRESHOLD_SUSPICIOUS:
            tx.status = "suspicious"
        else:
            tx.status = "approved"

        analysis = FraudAnalysis(
            transaction_id=tx.id,
            model_version=mv.version,
            risk_score=Decimal(str(round(risk_score, 4))),
            risk_level=risk_level,
            prediction=prediction,
            analysis_details={"features": features, "factors": result["factors"], "risk_level": risk_level},
            processing_time_ms=processing_ms,
        )
        analysis = self.fraud_repo.create(analysis)
        self.tx_repo.update(tx)
        try:
            AuditService(self.db).log(action="fraud.analyzed", entity_type="fraud_analysis", entity_id=analysis.id, details={"transaction_id": str(tx.id), "risk_score": risk_score, "risk_level": risk_level})
        except Exception:
            pass

        # alert if suspicious/fraudulent
        if tx.status in ("suspicious", "fraudulent"):
            severity = "critical" if tx.status == "fraudulent" else "medium"
            if risk_score >= 0.9:
                severity = "critical"
            elif risk_score >= 0.7:
                severity = "high"
            elif risk_score >= 0.4:
                severity = "medium"
            else:
                severity = "low"
            alert = Alert(
                transaction_id=tx.id,
                fraud_analysis_id=analysis.id,
                severity=severity,
                description=f"Transaction flagged as {tx.status} (risk {risk_score:.2f})",
                status="open",
            )
            self.alert_repo.create(alert)

        return analysis

    def get_analysis(self, analysis_id) -> FraudAnalysis | None:
        return self.fraud_repo.get_by_id(analysis_id)

    def analyze_by_request(self, transaction_id) -> FraudAnalysis:
        return self.analyze_transaction(transaction_id)
