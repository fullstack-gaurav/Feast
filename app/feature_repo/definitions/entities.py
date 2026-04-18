"""Entity definitions — primary keys for feature joins."""

from feast import Entity
from feast.value_type import ValueType

user = Entity(
    name="user",
    join_keys=["user_id"],
    value_type=ValueType.INT64,
    description="Registered platform user",
    tags={"domain": "identity", "pii": "true"},
)

merchant = Entity(
    name="merchant",
    join_keys=["merchant_id"],
    value_type=ValueType.INT64,
    description="Merchant accepting payments on the platform",
    tags={"domain": "commerce"},
)

transaction = Entity(
    name="transaction",
    join_keys=["transaction_id"],
    value_type=ValueType.STRING,
    description="Individual payment transaction",
    tags={"domain": "payments"},
)
