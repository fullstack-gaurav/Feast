#!/usr/bin/env python3
"""Build a point-in-time correct training dataset from the offline store."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
from feast import FeatureStore

REPO_PATH = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Retrieve historical features for training")
    parser.add_argument("--repo-path", type=Path, default=REPO_PATH)
    parser.add_argument(
        "--feature-service",
        default="fraud_detection_training_v1",
        help="Feature service name registered in Feast",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=REPO_PATH / "data" / "training_dataset.parquet",
    )
    parser.add_argument("--sample-size", type=int, default=100)
    return parser.parse_args()


def build_entity_df(sample_size: int) -> pd.DataFrame:
    """Entity dataframe with labels for fraud model training."""
    now = datetime.now(timezone.utc)
    entity_df = pd.DataFrame(
        {
            "user_id": list(range(1, sample_size + 1)),
            "merchant_id": [1000 + (i % 50) for i in range(sample_size)],
            "transaction_id": [f"txn_train_{i}" for i in range(sample_size)],
            "event_timestamp": [now - timedelta(hours=i % 72) for i in range(sample_size)],
            "is_fraud": [i % 17 == 0 for i in range(sample_size)],
        }
    )
    return entity_df


def main() -> int:
    args = parse_args()
    fs = FeatureStore(repo_path=str(args.repo_path))

    entity_df = build_entity_df(args.sample_size)
    job = fs.get_historical_features(
        entity_df=entity_df,
        features=fs.get_feature_service(args.feature_service),
    )
    training_df = job.to_df()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    training_df.to_parquet(args.output, index=False)

    print(f"Training dataset: {len(training_df)} rows × {len(training_df.columns)} columns")
    print(f"Saved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
