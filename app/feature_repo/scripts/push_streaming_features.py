#!/usr/bin/env python3
"""Push real-time velocity features via Feast Push API."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from feast import FeatureStore

REPO_PATH = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Push streaming features to online store")
    parser.add_argument("--repo-path", type=Path, default=REPO_PATH)
    parser.add_argument("--user-id", type=int, default=42)
    parser.add_argument("--txn-count-1h", type=int, default=5)
    parser.add_argument("--txn-amount-1h", type=float, default=250.0)
    parser.add_argument("--distinct-merchants-1h", type=int, default=3)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    fs = FeatureStore(repo_path=str(args.repo_path))

    df = pd.DataFrame(
        [
            {
                "user_id": args.user_id,
                "event_timestamp": datetime.now(timezone.utc),
                "txn_count_1h": args.txn_count_1h,
                "txn_amount_1h": args.txn_amount_1h,
                "distinct_merchants_1h": args.distinct_merchants_1h,
            }
        ]
    )

    fs.push("user_velocity_push", df)
    print(f"Pushed velocity features for user_id={args.user_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
