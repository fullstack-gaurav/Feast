#!/usr/bin/env python3
"""Materialize offline features into the online store."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from feast import FeatureStore

REPO_PATH = Path(__file__).resolve().parent.parent

# Push-only views are populated via the Push API, not batch materialization.
PUSH_ONLY_VIEWS = {"user_velocity_v1"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Materialize Feast features to online store")
    parser.add_argument(
        "--repo-path",
        type=Path,
        default=REPO_PATH,
        help="Path to the Feast feature repository",
    )
    parser.add_argument(
        "--config",
        type=Path,
        default=None,
        help="Optional feature_store.yaml path (e.g. configs/production/feature_store.yaml)",
    )
    parser.add_argument(
        "--start",
        type=str,
        default=None,
        help="Materialization start datetime (ISO 8601). Defaults to 7 days ago.",
    )
    parser.add_argument(
        "--end",
        type=str,
        default=None,
        help="Materialization end datetime (ISO 8601). Defaults to now.",
    )
    parser.add_argument(
        "--feature-views",
        nargs="*",
        default=None,
        help="Optional list of feature view names to materialize",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    end = datetime.fromisoformat(args.end) if args.end else datetime.now(timezone.utc)
    start = (
        datetime.fromisoformat(args.start)
        if args.start
        else end - timedelta(days=7)
    )

    fs = FeatureStore(repo_path=str(args.repo_path), fs_yaml_file=args.config)

    if args.feature_views:
        feature_views = args.feature_views
    else:
        feature_views = [
            fv.name
            for fv in fs.list_feature_views()
            if fv.name not in PUSH_ONLY_VIEWS
        ]

    print(f"Materializing {args.repo_path} from {start} to {end}")
    print(f"Feature views: {', '.join(feature_views)}")
    fs.materialize(
        start_date=start,
        end_date=end,
        feature_views=feature_views,
    )
    print("Materialization complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
