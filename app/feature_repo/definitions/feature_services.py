"""Feature services — versioned bundles for training and serving."""

from feast import FeatureService

from definitions.feature_views import (
    fraud_risk_signals,
    merchant_stats_fv,
    transaction_features_fv,
    user_activity_fv,
    user_profile_fv,
    user_velocity_fv,
)

fraud_detection_training_v1 = FeatureService(
    name="fraud_detection_training_v1",
    features=[
        user_profile_fv,
        user_activity_fv,
        merchant_stats_fv,
        transaction_features_fv,
    ],
    description="Batch feature bundle for fraud model training (point-in-time correct)",
    tags={"model": "fraud_v1", "mode": "training"},
)

fraud_detection_serving_v1 = FeatureService(
    name="fraud_detection_serving_v1",
    features=[
        user_profile_fv,
        user_activity_fv,
        user_velocity_fv,
        merchant_stats_fv,
        transaction_features_fv,
        fraud_risk_signals,
    ],
    description="Full feature bundle for real-time fraud scoring (includes push + on-demand)",
    tags={"model": "fraud_v1", "mode": "serving", "sla_ms": "50"},
)

recommendation_v1 = FeatureService(
    name="recommendation_v1",
    features=[
        user_profile_fv,
        user_activity_fv,
        merchant_stats_fv,
    ],
    description="Feature bundle for merchant recommendation models",
    tags={"model": "rec_v1"},
)

user_profile_serving_v1 = FeatureService(
    name="user_profile_serving_v1",
    features=[user_profile_fv, user_activity_fv],
    description="Lightweight user features for personalization APIs",
    tags={"model": "personalization"},
)
