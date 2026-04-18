"""Integration tests for Orate Feast feature definitions."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd
import pytest
from feast import FeatureStore

REPO_PATH = Path(__file__).resolve().parent.parent / "Orate_fs" / "feature_repo"


@pytest.fixture(scope="module")
def feature_store() -> FeatureStore:
    return FeatureStore(repo_path=str(REPO_PATH))


def test_registry_contains_entities(feature_store: FeatureStore) -> None:
    entities = {e.name for e in feature_store.list_entities()}
    assert entities >= {"user", "merchant", "transaction"}


def test_registry_contains_feature_views(feature_store: FeatureStore) -> None:
    views = {fv.name for fv in feature_store.list_feature_views()}
    assert "user_profile_v1" in views
    assert "user_activity_v1" in views
    assert "merchant_stats_v1" in views


def test_registry_contains_feature_services(feature_store: FeatureStore) -> None:
    services = {fs.name for fs in feature_store.list_feature_services()}
    assert "fraud_detection_training_v1" in services
    assert "fraud_detection_serving_v1" in services
    assert "recommendation_v1" in services


def test_historical_features_point_in_time(feature_store: FeatureStore) -> None:
    data_dir = REPO_PATH / "data"
    user_activity = pd.read_parquet(data_dir / "user_activity.parquet")
    merchant_stats = pd.read_parquet(data_dir / "merchant_stats.parquet")

    user_row = user_activity[user_activity["user_id"] == 1].iloc[0]
    merchant_row = merchant_stats[merchant_stats["merchant_id"] == 1000].iloc[0]

    entity_df = pd.DataFrame(
        {
            "user_id": [int(user_row["user_id"])],
            "merchant_id": [int(merchant_row["merchant_id"])],
            "event_timestamp": [user_row["event_timestamp"] + timedelta(seconds=1)],
        }
    )

    job = feature_store.get_historical_features(
        entity_df=entity_df,
        features=feature_store.get_feature_service("recommendation_v1"),
    )
    df = job.to_df()

    assert len(df) == 1
    assert "user_id" in df.columns
    assert "country_code" in df.columns
    assert "monthly_volume_usd" in df.columns
    assert df["txn_count_7d"].notna().any()


def test_online_features_after_materialization(feature_store: FeatureStore) -> None:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=30)
    batch_views = [
        fv.name
        for fv in feature_store.list_feature_views()
        if fv.name != "user_velocity_v1"
    ]
    feature_store.materialize(start_date=start, end_date=end, feature_views=batch_views)

    response = feature_store.get_online_features(
        features=feature_store.get_feature_service("user_profile_serving_v1"),
        entity_rows=[{"user_id": 1}],
    ).to_dict()

    assert response["user_id"] == [1]
