from datetime import timedelta
from feast import Entity, FeatureView, Field, FileSource, ValueType
from feast.types import Int64, Float32

customer_entity=Entity(name="customer",join_keys=["customer_id"],value_type=ValueType.STRING)
customer_stats_source=FileSource(name="customer_stats_source",path="data/customer_features.parquet",timestamp_field="event_timestamp",created_timestamp_column="created_timestamp")
customer_activity_fv=FeatureView(name="customer_activity_features",entities=[customer_entity],ttl=timedelta(days=90),schema=[Field(name="prior_orders_last_7d",dtype=Int64),Field(name="avg_payment_value",dtype=Float32),Field(name="max_installments_hist",dtype=Int64),Field(name="credit_card_ratio",dtype=Float32)],online=True,source=customer_stats_source)
