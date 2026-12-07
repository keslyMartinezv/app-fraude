"""Inference helpers for the fraud detection model."""
from __future__ import annotations

import os
import sys

if not __package__:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    __package__ = "backend.app.ml"
import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import numpy as np

from .features import FEATURE_COLUMNS, features_to_vector
from .model_registry import (
    get_latest_model_path,
    get_metadata_path,
    get_scaler_path,
)

# Optional settings import
try:
    from app.core.config import settings

    _THR_SUSPICIOUS = float(settings.RISK_THRESHOLD_SUSPICIOUS)
    _THR_FRAUDULENT = float(settings.RISK_THRESHOLD_FRAUDULENT)
except Exception:
    _THR_SUSPICIOUS = 0.4
    _THR_FRAUDULENT = 0.7

_CACHED: Dict[str, Any] = {}


def _load_metadata() -> Dict[str, Any]:
    path = get_metadata_path()
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}


def load_artifacts() -> Optional[Dict[str, Any]]:
    """Load model artifacts; return None if unavailable."""
    global _CACHED
    if _CACHED:
        return _CACHED

    model_path = get_latest_model_path()
    if not model_path.exists():
        return None

    try:
        artifact = joblib.load(model_path)
    except Exception:
        return None

    if not isinstance(artifact, dict):
        return None

    model = artifact.get("model")
    scaler = artifact.get("scaler")
    if scaler is None:
        sp = get_scaler_path()
        if sp.exists():
            try:
                scaler = joblib.load(sp)
            except Exception:
                scaler = None
    if model is None or scaler is None:
        return None

    feature_names = artifact.get("feature_names") or artifact.get("feature_columns") or FEATURE_COLUMNS
    metadata = artifact.get("metadata") or _load_metadata()
    if not metadata:
        metadata = _load_metadata()

    _CACHED = {
        "artifact": artifact,
        "model": model,
        "scaler": scaler,
        "feature_names": list(feature_names),
        "version": artifact.get("version") or metadata.get("version", ""),
        "model_name": artifact.get("model_name") or metadata.get("model_name", "fraud_detection"),
        "algorithm": artifact.get("algorithm") or metadata.get("algorithm", ""),
        "metrics": artifact.get("metrics") or metadata.get("metrics", {}),
        "metadata": metadata,
        "path": str(model_path),
    }
    return _CACHED


def reset_cache() -> None:
    global _CACHED
    _CACHED = {}


def ensure_model() -> Dict[str, Any]:
    """Ensure a model is available, training if necessary."""
    cached = load_artifacts()
    if cached is not None:
        return cached
    # Train if missing
    try:
        from .train import train_model

        train_model()
        reset_cache()
        cached = load_artifacts()
        if cached is not None:
            return cached
    except Exception:
        pass
    raise RuntimeError("No model artifacts available and training failed")


def is_model_available() -> bool:
    return load_artifacts() is not None


def _risk_score(model: Any, scaler: Any, X_scaled: np.ndarray) -> float:
    # Supervised classifiers with predict_proba
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(X_scaled)
        # fraud class is index 1 if present
        classes = list(getattr(model, "classes_", [0, 1]))
        if 1 in classes:
            idx = classes.index(1)
            return float(proba[0][idx])
        return float(proba[0][-1])
    # Isolation forest: decision_function (lower = more anomalous)
    if hasattr(model, "decision_function"):
        df = float(model.decision_function(X_scaled)[0])
        # map to 0..1 via sigmoid of negative score
        return float(1.0 / (1.0 + np.exp(df)))
    # Fallback
    pred = model.predict(X_scaled)
    return float(pred[0]) if np.isscalar(pred[0]) else 0.5


def _top_factors(model: Any, feature_names: List[str], values: List[float], top_k: int = 5) -> List[Any]:
    factors: List[Any] = []
    importances = getattr(model, "feature_importances_", None)
    if importances is not None:
        order = sorted(range(len(feature_names)), key=lambda i: float(importances[i]), reverse=True)
        for i in order[:top_k]:
            factors.append({
                "feature": feature_names[i],
                "value": values[i],
                "importance": float(importances[i]),
            })
        return factors
    coefs = getattr(model, "coef_", None)
    if coefs is not None:
        coefs = np.asarray(coefs).ravel()
        # pad/truncate
        n = min(len(coefs), len(feature_names))
        order = sorted(range(n), key=lambda i: abs(float(coefs[i])), reverse=True)
        for i in order[:top_k]:
            factors.append({
                "feature": feature_names[i],
                "value": values[i],
                "coefficient": float(coefs[i]),
            })
        return factors
    # SHAP fallback attempt
    try:
        import shap  # type: ignore

        explainer = shap.Explainer(model)
        shap_values = explainer(np.array(values).reshape(1, -1))
        vals = np.abs(shap_values.values).ravel()
        order = sorted(range(len(feature_names)), key=lambda i: float(vals[i]), reverse=True)
        for i in order[:top_k]:
            factors.append({
                "feature": feature_names[i],
                "value": values[i],
                "shap": float(vals[i]),
            })
        return factors
    except Exception:
        pass
    # last resort: sort by absolute value
    order = sorted(range(len(feature_names)), key=lambda i: abs(values[i]), reverse=True)
    for i in order[:top_k]:
        factors.append({"feature": feature_names[i], "value": values[i]})
    return factors


def predict(features: Any, threshold_suspicious: Optional[float] = None, threshold_fraudulent: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """Predict fraud risk from feature dict/list/array. Returns None if model missing."""
    cached = load_artifacts()
    if cached is None:
        try:
            cached = ensure_model()
        except Exception:
            return None
    if cached is None:
        return None

    model = cached["model"]
    scaler = cached["scaler"]
    feature_names = cached["feature_names"]

    if isinstance(features, dict):
        vec = [float(features.get(name, 0.0) or 0.0) for name in feature_names]
    elif isinstance(features, (list, tuple)):
        vec = [float(x) for x in features]
    else:
        try:
            import pandas as pd

            if isinstance(features, pd.Series):
                vec = [float(features.get(name, 0.0) or 0.0) for name in feature_names]
            else:
                vec = [float(x) for x in list(features)]
        except Exception:
            vec = [0.0 for _ in feature_names]

    # pad/truncate
    if len(vec) < len(feature_names):
        vec = vec + [0.0] * (len(feature_names) - len(vec))
    if len(vec) > len(feature_names):
        vec = vec[: len(feature_names)]

    X = np.array(vec, dtype=float).reshape(1, -1)
    try:
        Xs = scaler.transform(X)
    except Exception:
        Xs = X

    score = _risk_score(model, scaler, Xs)

    thr_suspicious = _THR_SUSPICIOUS if threshold_suspicious is None else float(threshold_suspicious)
    thr_fraudulent = _THR_FRAUDULENT if threshold_fraudulent is None else float(threshold_fraudulent)

    if score < thr_suspicious:
        risk_level = "approved"
    elif score < thr_fraudulent:
        risk_level = "suspicious"
    else:
        risk_level = "fraudulent"

    prediction = risk_level

    factors = _top_factors(model, feature_names, vec)

    return {
        "prediction": prediction,
        "risk_score": float(score),
        "risk_level": risk_level,
        "factors": factors,
    }


# Re-export train_model for backward compatibility with ml_service imports.
def train_model(*args, **kwargs):
    from .train import train_model as _train

    reset_cache()
    return _train(*args, **kwargs)


# Backwards-compatible aliases
ensure_model_cached = ensure_model
