from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import List


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "Bank Fraud Detection API"
    ENV: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/fraud_db"

    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    BACKEND_CORS_ORIGINS: str = "http://localhost:4200,http://localhost:3000"

    MODEL_DIR: str = "models"
    MODEL_ARTIFACT_DIR: str = "models"

    RISK_THRESHOLD_SUSPICIOUS: float = 0.4
    RISK_THRESHOLD_FRAUDULENT: float = 0.7

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.BACKEND_CORS_ORIGINS.split(",") if o.strip()]

    @property
    def model_artifact_dir(self) -> str:
        return self.MODEL_DIR or self.MODEL_ARTIFACT_DIR


settings = Settings()
