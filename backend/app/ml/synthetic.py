"""Synthetic fraud dataset generation."""
from __future__ import annotations

import os
import sys
import csv
import random

if not __package__:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..")))
    __package__ = "backend.app.ml"
from datetime import datetime, timedelta
from typing import Any, Dict, List

import numpy as np

from .features import build_features, FEATURE_COLUMNS
from .model_registry import get_dataset_path


TRANSACTION_TYPES = [
    "purchase",
    "payment",
    "withdrawal",
    "transfer",
    "wire_transfer",
    "online_payment",
    "deposit",
    "atm",
    "pos",
]

COUNTRIES = ["US", "GB", "DE", "FR", "CA", "AU", "BR", "MX", "IN", "RU", "NG", "VE", "PK", "TR", "UA"]
COUNTRY_WEIGHTS = [0.30, 0.10, 0.08, 0.06, 0.06, 0.05, 0.06, 0.05, 0.06, 0.03, 0.03, 0.02, 0.02, 0.04, 0.04]

DEVICES = [f"dev_{i}" for i in range(30)]


def _make_transaction(rng: np.random.Generator, customer_id: str, base_date: datetime, device_pool: List[str]) -> Dict[str, Any]:
    amount = float(np.clip(rng.lognormal(mean=6.0, sigma=1.4), 1.0, 50000.0))
    country = random.choices(COUNTRIES, weights=COUNTRY_WEIGHTS, k=1)[0]
    if random.random() < 0.75 and device_pool:
        device_id = random.choice(device_pool)
    else:
        new_dev = f"dev_{random.randint(100, 999)}"
        device_pool.append(new_dev)
        device_id = new_dev
    tx_type = random.choice(TRANSACTION_TYPES)
    return {
        "customer_id": customer_id,
        "amount": amount,
        "currency": "USD",
        "transaction_type": tx_type,
        "transaction_date": base_date,
        "location": "online" if "online" in tx_type else "branch",
        "country": country,
        "device_id": device_id,
        "status": "pending",
    }


def generate_dataset(n_samples: int = 10000, random_state: int = 42):
    """Generate a synthetic fraud dataset with ~5% fraud rate.

    Returns (X, y, rows) where X is np.ndarray (n, n_features), y is np.ndarray (n,),
    and rows is a list of dicts including feature values and 'is_fraud'.
    """
    random.seed(random_state)
    rng = np.random.default_rng(random_state)

    num_customers = max(1, n_samples // 5)
    customers = [f"CUST_{i:05d}" for i in range(num_customers)]

    all_rows: List[Dict[str, Any]] = []
    collected = 0

    base_counts = np.ones(num_customers, dtype=int)
    remaining = n_samples - num_customers
    weights = rng.random(num_customers) + 0.1
    weights = weights / weights.sum()
    extra = rng.multinomial(remaining, weights)
    per_customer_counts = base_counts + extra

    for ci, cust in enumerate(customers):
        if collected >= n_samples:
            break
        n_tx = int(per_customer_counts[ci])
        if collected + n_tx > n_samples:
            n_tx = n_samples - collected
        if n_tx <= 0:
            continue

        device_pool: List[str] = [f"dev_{random.randint(0, 29)}"]
        start_offset_days = int(rng.integers(0, 120))
        base = datetime.now() - timedelta(days=start_offset_days)
        history: List[Dict[str, Any]] = []

        cursor = base
        tx_list: List[Dict[str, Any]] = []
        for _ in range(n_tx):
            cursor = cursor + timedelta(hours=float(rng.integers(1, 72)))
            tx = _make_transaction(rng, cust, cursor, device_pool)
            tx_list.append(tx)

        tx_list.sort(key=lambda t: t["transaction_date"])

        for tx in tx_list:
            features = build_features(tx, history)
            row = {col: float(features[col]) for col in FEATURE_COLUMNS}
            all_rows.append(row)
            history.append(tx)
            collected += 1
            if collected >= n_samples:
                break

    # Latent fraud score to label ~5% as fraud
    amount = np.array([r["amount"] for r in all_rows], dtype=float)
    hour = np.array([r["hour"] for r in all_rows], dtype=float)
    country_risk = np.array([r["country_risk"] for r in all_rows], dtype=float)
    device_novelty = np.array([r["device_novelty"] for r in all_rows], dtype=float)
    frequency_count = np.array([r["frequency_count"] for r in all_rows], dtype=float)
    deviation = np.array([r["deviation_from_avg"] for r in all_rows], dtype=float)
    avg_amount = np.array([r["avg_amount"] for r in all_rows], dtype=float).clip(1, None)
    tx_type = np.array([r["transaction_type_encoded"] for r in all_rows], dtype=float)
    time_since = np.array([r["time_since_last_tx"] for r in all_rows], dtype=float)

    deviation_ratio = np.abs(deviation) / np.maximum(avg_amount, 1.0)

    score = (
        0.00003 * amount
        + 1.8 * country_risk
        + 1.3 * device_novelty
        + (hour < 5).astype(float) * 0.9
        + 0.12 * frequency_count
        + 0.7 * np.clip(deviation_ratio, 0, 5)
        + 0.4 * (tx_type >= 4).astype(float)
        + 0.3 * (time_since < 1).astype(float)
        + rng.normal(0.0, 0.6, size=len(all_rows))
    )

    threshold = float(np.percentile(score, 95.0))
    labels = (score >= threshold).astype(int)

    for i, r in enumerate(all_rows):
        r["is_fraud"] = int(labels[i])

    X = np.array([[r[col] for col in FEATURE_COLUMNS] for r in all_rows], dtype=float)
    y = np.array(labels, dtype=int)
    return X, y, all_rows


def save_dataset(rows, path=None) -> str:
    target = path if path is not None else get_dataset_path()
    from pathlib import Path

    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(FEATURE_COLUMNS + ["is_fraud"])
        for r in rows:
            writer.writerow([r[col] for col in FEATURE_COLUMNS] + [r["is_fraud"]])
    return str(target)


def generate_and_save(n_samples: int = 10000, random_state: int = 42, path=None):
    X, y, rows = generate_dataset(n_samples=n_samples, random_state=random_state)
    save_dataset(rows, path if path is not None else get_dataset_path())
    return X, y, rows


if __name__ == "__main__":
    X, y, rows = generate_and_save()
    rate = float(y.mean()) if len(y) else 0.0
    print(f"Saved dataset: {get_dataset_path()} shape=({len(rows)}, {len(FEATURE_COLUMNS)}) fraud_rate={rate:.4f}")
