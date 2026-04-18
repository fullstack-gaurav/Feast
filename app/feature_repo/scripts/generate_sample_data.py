#!/usr/bin/env python3
"""Generate synthetic parquet datasets for local development and CI."""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
RNG = np.random.default_rng(42)


def _timestamps(n: int, days_back: int = 30) -> pd.Series:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days_back)
    offsets = RNG.integers(0, days_back * 24 * 3600, size=n)
    return pd.to_datetime([start + timedelta(seconds=int(s)) for s in offsets], utc=True)


def generate_user_profiles(n_users: int = 500) -> pd.DataFrame:
    countries = ["US", "GB", "DE", "FR", "IN", "CA"]
    tiers = ["low", "medium", "high"]
    user_ids = np.arange(1, n_users + 1)
    ts = _timestamps(n_users)

    return pd.DataFrame(
        {
            "user_id": user_ids,
            "event_timestamp": ts,
            "created_at": ts - pd.to_timedelta(RNG.integers(1, 365, n_users), unit="D"),
            "country_code": RNG.choice(countries, n_users),
            "account_age_days": RNG.integers(30, 2000, n_users),
            "is_verified": RNG.choice([True, False], n_users, p=[0.85, 0.15]),
            "risk_tier": RNG.choice(tiers, n_users, p=[0.7, 0.2, 0.1]),
        }
    )


def generate_user_activity(n_users: int = 500, rows_per_user: int = 5) -> pd.DataFrame:
    records = []
    for user_id in range(1, n_users + 1):
        for _ in range(rows_per_user):
            records.append(
                {
                    "user_id": user_id,
                    "event_timestamp": _timestamps(1)[0],
                    "created_at": datetime.now(timezone.utc),
                    "txn_count_7d": int(RNG.integers(0, 50)),
                    "txn_amount_7d": float(RNG.uniform(0, 5000)),
                    "avg_txn_amount_30d": float(RNG.uniform(10, 500)),
                    "distinct_merchants_30d": int(RNG.integers(1, 30)),
                    "failed_txn_ratio_7d": float(RNG.uniform(0, 0.3)),
                }
            )
    return pd.DataFrame(records)


def generate_merchant_stats(n_merchants: int = 100) -> pd.DataFrame:
    categories = ["retail", "food", "travel", "digital", "services"]
    merchant_ids = np.arange(1000, 1000 + n_merchants)
    ts = _timestamps(n_merchants)

    return pd.DataFrame(
        {
            "merchant_id": merchant_ids,
            "event_timestamp": ts,
            "created_at": ts,
            "category": RNG.choice(categories, n_merchants),
            "monthly_volume_usd": RNG.uniform(1000, 500000, n_merchants).astype(float),
            "chargeback_rate_30d": RNG.uniform(0, 0.05, n_merchants).astype(float),
            "avg_rating": RNG.uniform(3.0, 5.0, n_merchants).astype(float),
            "active_user_count_30d": RNG.integers(10, 5000, n_merchants),
        }
    )


def generate_transaction_features(n_txns: int = 2000) -> pd.DataFrame:
    methods = ["card", "wallet", "bank_transfer"]
    currencies = ["USD", "EUR", "GBP"]
    ts = _timestamps(n_txns)

    return pd.DataFrame(
        {
            "transaction_id": [f"txn_{i}" for i in range(1, n_txns + 1)],
            "user_id": RNG.integers(1, 501, n_txns),
            "merchant_id": RNG.integers(1000, 1100, n_txns),
            "event_timestamp": ts,
            "created_at": ts,
            "amount_usd": RNG.uniform(1, 2000, n_txns).astype(float),
            "currency": RNG.choice(currencies, n_txns),
            "payment_method": RNG.choice(methods, n_txns),
            "device_trust_score": RNG.uniform(0.1, 1.0, n_txns).astype(float),
            "is_international": RNG.choice([True, False], n_txns, p=[0.2, 0.8]),
        }
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Feast sample parquet data")
    parser.add_argument("--output-dir", type=Path, default=DATA_DIR)
    args = parser.parse_args()

    args.output_dir.mkdir(parents=True, exist_ok=True)

    datasets = {
        "user_profiles.parquet": generate_user_profiles(),
        "user_activity.parquet": generate_user_activity(),
        "merchant_stats.parquet": generate_merchant_stats(),
        "transaction_features.parquet": generate_transaction_features(),
    }

    for filename, df in datasets.items():
        path = args.output_dir / filename
        df.to_parquet(path, index=False)
        print(f"Wrote {len(df):>5} rows → {path}")


if __name__ == "__main__":
    main()
