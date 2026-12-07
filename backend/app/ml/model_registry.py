"""Model registry and path helpers for fraud detection artifacts."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

import os

# backend/app/ml/model_registry.py -> parents[2] == backend root
BACKEND_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BACKEND_DIR.parent
_env_model_dir = os.getenv("MODEL_DIR")
MODELS_DIR = Path(_env_model_dir) if _env_model_dir else (BACKEND_DIR / "models")
DATA_DIR = BACKEND_DIR / "data"
DOCS_DIR = PROJECT_ROOT / "docs"

MODEL_NAME = "fraud_detection"
MODEL_VERSION = "1.0.0"


def get_project_root() -> Path:
    return PROJECT_ROOT


def get_backend_dir() -> Path:
    return BACKEND_DIR


def get_models_dir() -> Path:
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return MODELS_DIR


def get_data_dir() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR


def get_docs_dir() -> Path:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    return DOCS_DIR


def get_dataset_path() -> Path:
    return get_data_dir() / "fraud_dataset.csv"


def get_model_path(version: Optional[str] = None) -> Path:
    v = version or MODEL_VERSION
    return get_models_dir() / f"{MODEL_NAME}_{v}.joblib"


def get_scaler_path() -> Path:
    return get_models_dir() / "scaler.joblib"


def get_metadata_path() -> Path:
    return get_models_dir() / "model_metadata.json"


def get_latest_model_path() -> Path:
    d = get_models_dir()
    files = sorted(d.glob(f"{MODEL_NAME}_*.joblib"))
    if files:
        return files[-1]
    return get_model_path()


def version_string() -> str:
    return MODEL_VERSION
