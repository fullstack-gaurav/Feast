#!/usr/bin/env python3
"""Online feature retrieval for real-time model inference."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from feast import FeatureStore

REPO_PATH = Path(__file__).resolve().parent.parent


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fetch online features for inference")
    parser.add_argument("--repo-path", type=Path, default=REPO_PATH)
    parser.add_argument("--feature-service", default="fraud_detection_serving_v1")
    parser.add_argument("--user-id", type=int, default=42)
    parser.add_argument("--merchant-id", type=int, default=1001)
    parser.add_argument("--transaction-id", default="txn_live_001")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    fs = FeatureStore(repo_path=str(args.repo_path))

    feature_vector = fs.get_online_features(
        features=fs.get_feature_service(args.feature_service),
        entity_rows=[
            {
                "user_id": args.user_id,
                "merchant_id": args.merchant_id,
                "transaction_id": args.transaction_id,
            }
        ],
    ).to_dict()

    print(json.dumps(feature_vector, indent=2, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
