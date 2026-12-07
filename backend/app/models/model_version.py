from __future__ import annotations
import uuid
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import String, DateTime, Numeric, Boolean, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.types import Uuid
from app.core.database import Base


class ModelVersion(Base):
    __tablename__ = "model_versions"
    __table_args__ = (UniqueConstraint("model_name", "version", name="uq_model_name_version"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=uuid.uuid4)
    model_name: Mapped[str] = mapped_column(String(100), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    algorithm: Mapped[str] = mapped_column(String(50), nullable=False)
    precision: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    recall: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    accuracy: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    f1_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    false_positive_rate: Mapped[Decimal | None] = mapped_column(Numeric(5, 4), nullable=True)
    training_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    model_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)

    trainings = relationship("ModelTraining", back_populates="model_version", cascade="all, delete-orphan")
