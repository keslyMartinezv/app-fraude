"""Training pipeline for fraud detection models."""
from __future__ import annotations

import os
import sys

if not __package__:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    __package__ = "backend.app.ml"
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional

import joblib
import numpy as np
from sklearn.ensemble import (
    GradientBoostingClassifier,
    IsolationForest,
    RandomForestClassifier,
)
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from .features import FEATURE_COLUMNS
from .model_registry import (
    get_dataset_path,
    get_latest_model_path,
    get_metadata_path,
    get_model_path,
    get_scaler_path,
    MODEL_NAME,
    MODEL_VERSION,
)
from .synthetic import generate_dataset, save_dataset


ALGORITHMS = ["random_forest", "isolation_forest", "logistic_regression", "gradient_boosting"]


def _compute_metrics(y_true, y_pred) -> Dict[str, Any]:
    cm = confusion_matrix(y_true, y_pred).tolist()
    tn = cm[0][0] if len(cm) > 0 and len(cm[0]) > 0 else 0
    fp = cm[0][1] if len(cm) > 0 and len(cm[0]) > 1 else 0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return {
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "f1_score": float(f1_score(y_true, y_pred, zero_division=0)),
        "false_positive_rate": float(fpr),
        "confusion_matrix": cm,
    }


def _build_model(name: str, random_state: int = 42):
    if name == "random_forest":
        return RandomForestClassifier(n_estimators=200, random_state=random_state, n_jobs=-1, class_weight="balanced")
    if name == "isolation_forest":
        return IsolationForest(n_estimators=200, contamination=0.05, random_state=random_state, n_jobs=-1)
    if name == "logistic_regression":
        return LogisticRegression(max_iter=1000, random_state=random_state, class_weight="balanced")
    if name == "gradient_boosting":
        return GradientBoostingClassifier(n_estimators=200, random_state=random_state)
    raise ValueError(f"Unknown algorithm: {name}")


def train_model(
    dataset_size: int = 10000,
    algorithm: Optional[str] = None,
    random_state: int = 42,
    test_size: float = 0.2,
) -> Dict[str, Any]:
    """Train candidate models, evaluate, select best by F1, persist artifacts."""
    X, y, rows = generate_dataset(n_samples=dataset_size, random_state=random_state)
    save_dataset(rows, get_dataset_path())

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    candidates = ALGORITHMS if algorithm is None else [algorithm]
    # always train all four unless a single valid algorithm explicitly requested? Task wants all.
    if algorithm is not None and algorithm not in ALGORITHMS:
        candidates = ALGORITHMS
    # Per task, train all four models.
    candidates = ALGORITHMS

    all_metrics: Dict[str, Dict[str, Any]] = {}
    fitted: Dict[str, Any] = {}

    for name in candidates:
        model = _build_model(name, random_state=random_state)
        if name == "isolation_forest":
            model.fit(X_train_s)
            raw = model.predict(X_test_s)
            y_pred = np.where(raw == -1, 1, 0)
        else:
            model.fit(X_train_s, y_train)
            y_pred = model.predict(X_test_s)
        metrics = _compute_metrics(y_test, y_pred)
        all_metrics[name] = metrics
        fitted[name] = model
        print(f"[{name}] precision={metrics['precision']:.4f} recall={metrics['recall']:.4f} "
              f"accuracy={metrics['accuracy']:.4f} f1={metrics['f1_score']:.4f} "
              f"fpr={metrics['false_positive_rate']:.4f}")

    # select best by F1
    best_name = max(all_metrics.keys(), key=lambda n: all_metrics[n]["f1_score"])
    best_model = fitted[best_name]
    best_metrics = all_metrics[best_name]

    version = f"{MODEL_VERSION}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
    model_path = get_model_path(version)
    scaler_path = get_scaler_path()
    metadata_path = get_metadata_path()

    artifact = {
        "model": best_model,
        "scaler": scaler,
        "feature_names": FEATURE_COLUMNS,
        "version": version,
        "model_name": MODEL_NAME,
        "algorithm": best_name,
        "metrics": best_metrics,
        "all_metrics": all_metrics,
    }
    joblib.dump(artifact, model_path)
    joblib.dump(scaler, scaler_path)

    metadata = {
        "model_name": MODEL_NAME,
        "version": version,
        "algorithm": best_name,
        "feature_columns": FEATURE_COLUMNS,
        "metrics": best_metrics,
        "all_metrics": all_metrics,
        "training_date": datetime.now(timezone.utc).isoformat(),
        "dataset_size": int(len(y)),
        "model_path": str(model_path),
        "thresholds": {"approved": 0.4, "suspicious": 0.7},
    }
    with open(metadata_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2)

    # Write markdown report
    _write_report(all_metrics, best_name, best_metrics, version, len(y))

    print(f"\nBest model: {best_name} (F1={best_metrics['f1_score']:.4f})")
    print(f"Saved model: {model_path}")
    print(f"Saved scaler: {scaler_path}")
    print(f"Saved metadata: {metadata_path}")

    return {
        "model_name": MODEL_NAME,
        "version": version,
        "algorithm": best_name,
        "metrics": best_metrics,
        "all_metrics": all_metrics,
        "model_path": str(model_path),
        "feature_names": FEATURE_COLUMNS,
    }


def _write_report(all_metrics, best_name, best_metrics, version, dataset_size) -> None:
    docs_dir = Path(__file__).resolve().parents[3] / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    report_path = docs_dir / "ml-results.md"

    lines = []
    lines.append("# ML Results - Fraud Detection")
    lines.append("")
    lines.append(f"- Model name: {MODEL_NAME}")
    lines.append(f"- Version: {version}")
    lines.append(f"- Dataset size: {dataset_size}")
    lines.append(f"- Best model: {best_name}")
    lines.append(f"- Best F1: {best_metrics['f1_score']:.4f}")
    lines.append("")
    lines.append("## Model comparison (holdout)")
    lines.append("")
    lines.append("| Model | Precision | Recall | Accuracy | F1 | FPR |")
    lines.append("|---|---|---|---|---|---|")
    for name, m in all_metrics.items():
        marker = " **(best)**" if name == best_name else ""
        lines.append(
            f"| {name}{marker} | {m['precision']:.4f} | {m['recall']:.4f} | "
            f"{m['accuracy']:.4f} | {m['f1_score']:.4f} | {m['false_positive_rate']:.4f} |"
        )
    lines.append("")
    lines.append("## Best model confusion matrix")
    lines.append("")
    cm = best_metrics["confusion_matrix"]
    lines.append("```")
    lines.append(str(cm))
    lines.append("```")
    lines.append("")
    lines.append("## Best model metrics")
    lines.append("")
    for k in ("precision", "recall", "accuracy", "f1_score", "false_positive_rate"):
        lines.append(f"- {k}: {best_metrics[k]:.4f}")
    lines.append("")
    lines.append("## Features")
    lines.append("")
    for c in FEATURE_COLUMNS:
        lines.append(f"- {c}")
    lines.append("")

    with open(report_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def main():
    train_model()


if __name__ == "__main__":
    main()
