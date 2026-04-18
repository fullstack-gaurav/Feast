"""Feature view definitions."""

from datetime import timedelta

import pandas as pd
from feast import FeatureView, Field, PushSource
from feast.on_demand_feature_view import on_demand_feature_view
from feast.types import Bool, Float32, Float64, Int64, String

from definitions.entities import merchant, transaction, user
from definitions.sources import (
    merchant_stats_source,
    transaction_features_source,
    user_activity_source,
    user_profile_source,
)

# ---------------------------------------------------------------------------
# Batch feature views (offline → online materialization)
# ---------------------------------------------------------------------------

user_profile_fv = FeatureView(
    name="user_profile_v1",
    entities=[user],
    ttl=timedelta(days=365),
    schema=[
        Field(name="country_code", dtype=String, description="ISO 3166-1 alpha-2 country"),
        Field(name="account_age_days", dtype=Int64),
        Field(name="is_verified", dtype=Bool),
        Field(name="risk_tier", dtype=String, description="low | medium | high"),
    ],
    online=True,
    source=user_profile_source,
    tags={"team": "platform", "model": "fraud,recommendation"},
)

user_activity_fv = FeatureView(
    name="user_activity_v1",
    entities=[user],
    ttl=timedelta(days=7),
    schema=[
        Field(name="txn_count_7d", dtype=Int64),
        Field(name="txn_amount_7d", dtype=Float32),
        Field(name="avg_txn_amount_30d", dtype=Float32),
        Field(name="distinct_merchants_30d", dtype=Int64),
        Field(name="failed_txn_ratio_7d", dtype=Float32),
    ],
    online=True,
    source=user_activity_source,
    tags={"team": "platform", "model": "fraud"},
)

merchant_stats_fv = FeatureView(
    name="merchant_stats_v1",
    entities=[merchant],
    ttl=timedelta(days=30),
    schema=[
        Field(name="category", dtype=String),
        Field(name="monthly_volume_usd", dtype=Float32),
        Field(name="chargeback_rate_30d", dtype=Float32),
        Field(name="avg_rating", dtype=Float32),
        Field(name="active_user_count_30d", dtype=Int64),
    ],
    online=True,
    source=merchant_stats_source,
    tags={"team": "commerce", "model": "fraud,recommendation"},
)

transaction_features_fv = FeatureView(
    name="transaction_features_v1",
    entities=[transaction, user, merchant],
    ttl=timedelta(hours=24),
    schema=[
        Field(name="amount_usd", dtype=Float32),
        Field(name="currency", dtype=String),
        Field(name="payment_method", dtype=String),
        Field(name="device_trust_score", dtype=Float32),
        Field(name="is_international", dtype=Bool),
    ],
    online=True,
    source=transaction_features_source,
    tags={"team": "payments", "model": "fraud"},
)

# ---------------------------------------------------------------------------
# Streaming / real-time push source (fraud velocity signals)
# ---------------------------------------------------------------------------

user_velocity_push_source = PushSource(
    name="user_velocity_push",
    batch_source=user_activity_source,
)

user_velocity_fv = FeatureView(
    name="user_velocity_v1",
    entities=[user],
    ttl=timedelta(minutes=15),
    schema=[
        Field(name="txn_count_1h", dtype=Int64),
        Field(name="txn_amount_1h", dtype=Float32),
        Field(name="distinct_merchants_1h", dtype=Int64),
    ],
    online=True,
    source=user_velocity_push_source,
    tags={"team": "platform", "model": "fraud", "freshness": "realtime"},
)

# ---------------------------------------------------------------------------
# On-demand feature view (computed at request time)
# ---------------------------------------------------------------------------


@on_demand_feature_view(
    sources=[user_activity_fv, merchant_stats_fv],
    schema=[
        Field(name="user_merchant_risk_score", dtype=Float64),
        Field(name="velocity_adjusted_amount", dtype=Float64),
    ],
)
def fraud_risk_signals(inputs: pd.DataFrame) -> pd.DataFrame:
    """Combine user activity and merchant risk into derived fraud signals."""
    df = pd.DataFrame()
    df["user_merchant_risk_score"] = (
        inputs["failed_txn_ratio_7d"] * 0.4
        + inputs["chargeback_rate_30d"] * 0.6
    )
    df["velocity_adjusted_amount"] = inputs["txn_amount_7d"] / (
        inputs["txn_count_7d"].clip(lower=1)
    )
    return df
