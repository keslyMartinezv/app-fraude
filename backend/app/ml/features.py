"""Feature engineering for fraud detection."""
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional

import numpy as np

# Feature columns in the exact order used for model training/inference.
FEATURE_COLUMNS = [
    "amount",
    "hour",
    "dayofweek",
    "country_risk",
    "device_novelty",
    "frequency_count",
    "avg_amount",
    "time_since_last_tx",
    "deviation_from_avg",
    "transaction_type_encoded",
]

# Backwards-compatible alias used by older backend code.
FEATURE_NAMES = FEATURE_COLUMNS

COUNTRY_RISK_MAP: Dict[str, float] = {
    "US": 0.10,
    "GB": 0.10,
    "DE": 0.10,
    "FR": 0.12,
    "CA": 0.10,
    "AU": 0.10,
    "JP": 0.10,
    "SG": 0.12,
    "BR": 0.35,
    "MX": 0.35,
    "IN": 0.30,
    "CN": 0.30,
    "RU": 0.90,
    "NG": 0.90,
    "KP": 0.95,
    "IR": 0.95,
    "UA": 0.45,
    "TR": 0.40,
    "PK": 0.55,
    "VE": 0.60,
}

TRANSACTION_TYPE_ENCODING: Dict[str, int] = {
    "purchase": 0,
    "payment": 0,
    "deposit": 1,
    "withdrawal": 2,
    "transfer": 3,
    "wire_transfer": 4,
    "online_payment": 5,
    "ecommerce": 5,
    "atm": 2,
    "pos": 0,
    "international_transfer": 6,
    "crypto": 7,
}

HIGH_RISK_COUNTRIES = {"RU", "NG", "KP", "IR", "VE", "PK"}


def _get(obj: Any, key: str, default: Any = None) -> Any:
    if isinstance(obj, dict):
        return obj.get(key, default)
    try:
        return getattr(obj, key, default)
    except Exception:
        return default


def _parse_date(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            pass
    # fallback to now
    return datetime.now()


def build_features(transaction: Any, history: Optional[List[Any]] = None) -> Dict[str, Any]:
    """Build a feature dict from a transaction and its historical context."""
    history = history or []

    amount = float(_get(transaction, "amount", 0.0) or 0.0)
    tx_date = _parse_date(_get(transaction, "transaction_date", None))
    if tx_date.tzinfo is None:
        # keep naive; comparisons with naive history handled below
        pass

    hour = int(tx_date.hour)
    dayofweek = int(tx_date.weekday())

    country = str(_get(transaction, "country", "") or "").upper()
    country_risk = float(COUNTRY_RISK_MAP.get(country, 0.5 if country else 0.3))
    if country in HIGH_RISK_COUNTRIES:
        country_risk = max(country_risk, 0.9)

    device_id = _get(transaction, "device_id", None)
    history_devices = {_get(t, "device_id", None) for t in history}
    device_novelty = 1 if (device_id is None or device_id not in history_devices) else 0
    # A brand-new customer (no history) with a device is still "novel" context-wise.
    if not history:
        device_novelty = 1

    # frequency count: transactions in last 24 hours
    frequency_count = 0
    for t in history:
        t_date = _parse_date(_get(t, "transaction_date", None))
        try:
            delta_hours = abs((tx_date - t_date).total_seconds()) / 3600.0
        except Exception:
            delta_hours = 0.0
        if delta_hours <= 24.0:
            frequency_count += 1

    history_amounts = [float(_get(t, "amount", 0.0) or 0.0) for t in history]
    if history_amounts:
        avg_amount = float(np.mean(history_amounts))
    else:
        avg_amount = amount

    # time since last transaction (hours)
    if history:
        last_dates = [_parse_date(_get(t, "transaction_date", None)) for t in history]
        try:
            last_tx_date = max(d for d in last_dates)
            time_since_last_tx = max(0.0, (tx_date - last_tx_date).total_seconds() / 3600.0)
        except Exception:
            time_since_last_tx = 24.0
    else:
        time_since_last_tx = 24.0

    deviation_from_avg = float(amount - avg_amount)

    tx_type = str(_get(transaction, "transaction_type", "") or "").lower()
    transaction_type_encoded = int(TRANSACTION_TYPE_ENCODING.get(tx_type, 0))

    features = {
        "amount": float(amount),
        "hour": float(hour),
        "dayofweek": float(dayofweek),
        "country_risk": float(country_risk),
        "device_novelty": float(device_novelty),
        "frequency_count": float(frequency_count),
        "avg_amount": float(avg_amount),
        "time_since_last_tx": float(time_since_last_tx),
        "deviation_from_avg": float(deviation_from_avg),
        "transaction_type_encoded": float(transaction_type_encoded),
    }
    return features


def features_to_vector(features: Dict[str, Any]) -> List[float]:
    return [float(features.get(col, 0.0) or 0.0) for col in FEATURE_COLUMNS]


def make_feature_dataframe(records: List[Dict[str, Any]]):
    rows = []
    for r in records:
        rows.append([float(r.get(col, 0.0) or 0.0) for col in FEATURE_COLUMNS])
    return rows
