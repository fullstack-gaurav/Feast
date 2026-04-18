"""Offline data source definitions."""

from pathlib import Path

from feast import FileSource

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

user_profile_source = FileSource(
    name="user_profile_source",
    path=str(DATA_DIR / "user_profiles.parquet"),
    timestamp_field="event_timestamp",
    created_timestamp_column="created_at",
    description="User demographic and account attributes",
)

user_activity_source = FileSource(
    name="user_activity_source",
    path=str(DATA_DIR / "user_activity.parquet"),
    timestamp_field="event_timestamp",
    created_timestamp_column="created_at",
    description="Rolling user engagement and spend aggregates",
)

merchant_stats_source = FileSource(
    name="merchant_stats_source",
    path=str(DATA_DIR / "merchant_stats.parquet"),
    timestamp_field="event_timestamp",
    created_timestamp_column="created_at",
    description="Merchant volume, chargeback, and rating metrics",
)

transaction_features_source = FileSource(
    name="transaction_features_source",
    path=str(DATA_DIR / "transaction_features.parquet"),
    timestamp_field="event_timestamp",
    created_timestamp_column="created_at",
    description="Point-in-time transaction-level features for fraud models",
)
