# Databricks notebook source
# POC-03: Azure Event Hubs -> Databricks Structured Streaming -> Delta Lake
# Serverless-compatible version using:
#   - Azure Event Hubs Kafka endpoint
#   - Unity Catalog managed Volume
#   - Unity Catalog secret for the Event Hubs connection string

from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    LongType,
    DoubleType,
)


# COMMAND ----------
# 1) Configuration & Unity Catalog Volume Setup

CATALOG_NAME = "dbw_logistics_poc"
SCHEMA_NAME = "default"
VOLUME_NAME = "realtime"

# Ensure the Unity Catalog managed Volume exists.
# You already created this from Catalog Explorer, so this is safe/idempotent.
spark.sql(
    f"CREATE VOLUME IF NOT EXISTS {CATALOG_NAME}.{SCHEMA_NAME}.{VOLUME_NAME}"
)

# Correct Azure Event Hubs settings.
EVENT_HUB_NAMESPACE = "eh-logistics-poc-dev"
EVENT_HUB_NAME = "shipment-events"

# Read the full Event Hubs connection string from the Unity Catalog secret
# created under: dbw_logistics_poc.default.event-hub-connection-string
EVENT_HUB_CONNECTION_STRING = dbutils.secrets.get(
    catalog=CATALOG_NAME,
    schema=SCHEMA_NAME,
    key="event-hub-connection-string",
)

# Safe validation: never print the actual secret.
if not EVENT_HUB_CONNECTION_STRING:
    raise ValueError("Event Hubs connection string secret is empty.")

if not EVENT_HUB_CONNECTION_STRING.startswith("Endpoint=sb://"):
    raise ValueError(
        "Event Hubs secret is malformed. Expected the full connection string "
        "starting with 'Endpoint=sb://'."
    )

print(f"Event Hub namespace: {EVENT_HUB_NAMESPACE}")
print(f"Event Hub name: {EVENT_HUB_NAME}")
print("Secret loaded: True")
print(
    "Kafka bootstrap: "
    f"{EVENT_HUB_NAMESPACE}.servicebus.windows.net:9093"
)

# Unity Catalog Volume paths.
VOLUME_BASE = f"/Volumes/{CATALOG_NAME}/{SCHEMA_NAME}/{VOLUME_NAME}"

BRONZE_PATH = f"{VOLUME_BASE}/delta/bronze/shipment_events"
BRONZE_CHECKPOINT = (
    f"{VOLUME_BASE}/checkpoints/v3/bronze/shipment_events"
)

SILVER_PATH = f"{VOLUME_BASE}/delta/silver/shipment_events"
SILVER_CHECKPOINT = (
    f"{VOLUME_BASE}/checkpoints/v3/silver/shipment_events"
)

# Kafka SASL JAAS config for Azure Event Hubs.
JAAS = (
    "kafkashaded.org.apache.kafka.common.security.plain."
    "PlainLoginModule required "
    f'username="$ConnectionString" '
    f'password="{EVENT_HUB_CONNECTION_STRING}";'
)

kafka_options = {
    "kafka.bootstrap.servers": (
        f"{EVENT_HUB_NAMESPACE}.servicebus.windows.net:9093"
    ),
    "subscribe": EVENT_HUB_NAME,
    "kafka.sasl.mechanism": "PLAIN",
    "kafka.security.protocol": "SASL_SSL",
    "kafka.sasl.jaas.config": JAAS,
    # For this repeat-run POC, consume retained events not already recorded
    # by the checkpoint. Checkpoint state takes precedence after first run.
    "startingOffsets": "earliest",
    "failOnDataLoss": "false",
}


# COMMAND ----------
# 2) Define JSON Schema for Telemetry Events

event_schema = StructType(
    [
        StructField("event_id", StringType(), False),
        StructField("order_id", LongType(), False),
        StructField("event_type", StringType(), False),
        StructField("event_ts", StringType(), False),
        StructField("region", StringType(), False),
        StructField("revenue", DoubleType(), True),
        StructField("fulfillment_minutes", LongType(), True),
        StructField("producer_seq", LongType(), True),
    ]
)


# COMMAND ----------
# 3) Bronze Layer: Read Event Hubs through Kafka and persist raw payload

raw = (
    spark.readStream
    .format("kafka")
    .options(**kafka_options)
    .load()
)

bronze = (
    raw.select(
        F.col("key").cast("string").alias("kafka_key"),
        F.col("value").cast("string").alias("json_body"),
        F.col("topic"),
        F.col("partition"),
        F.col("offset"),
        F.col("timestamp").alias("eventhub_enqueued_ts"),
    )
    .withColumn("ingested_at", F.current_timestamp())
)

bronze_query = (
    bronze.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", BRONZE_CHECKPOINT)
    .trigger(availableNow=True)
    .start(BRONZE_PATH)
)

print(
    f"Bronze stream started (ID: {bronze_query.id}). "
    "Waiting for available events to finish..."
)

# availableNow=True is bounded, so wait until the run really finishes.
bronze_query.awaitTermination()
print("Bronze raw events successfully written.")


# COMMAND ----------
# 4) Silver Layer: Parse JSON, watermark, deduplicate and persist

parsed = (
    bronze
    .withColumn("j", F.from_json("json_body", event_schema))
    .select(
        "j.*",
        "partition",
        "offset",
        "eventhub_enqueued_ts",
        "ingested_at",
    )
    .withColumn("event_ts", F.to_timestamp("event_ts"))
    .filter(F.col("event_id").isNotNull())
)

# Apply a 10-minute event-time watermark and remove duplicate event_id values.
silver = (
    parsed
    .withWatermark("event_ts", "10 minutes")
    .dropDuplicatesWithinWatermark(["event_id"])
)

silver_query = (
    silver.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", SILVER_CHECKPOINT)
    .trigger(availableNow=True)
    .start(SILVER_PATH)
)

print(
    f"Silver stream started (ID: {silver_query.id}). "
    "Waiting for available events to finish..."
)

silver_query.awaitTermination()
print("Silver transformation completed successfully!")


# COMMAND ----------
# 5) Validate Bronze and Silver outputs

bronze_df = spark.read.format("delta").load(BRONZE_PATH)
silver_df = spark.read.format("delta").load(SILVER_PATH)

bronze_count = bronze_df.count()
silver_count = silver_df.count()
distinct_event_ids = silver_df.select("event_id").distinct().count()
duplicate_count = (
    silver_df.groupBy("event_id")
    .count()
    .filter(F.col("count") > 1)
    .count()
)

print(f"Bronze rows: {bronze_count}")
print(f"Silver rows: {silver_count}")
print(f"Distinct Silver event_id values: {distinct_event_ids}")
print(f"Duplicate event_id count in Silver (must be 0): {duplicate_count}")
print(f"Bronze path: {BRONZE_PATH}")
print(f"Silver path: {SILVER_PATH}")

if duplicate_count != 0:
    raise RuntimeError(
        f"Silver validation failed: duplicate event_id count = {duplicate_count}"
    )

if silver_count == 0:
    raise RuntimeError(
        "Silver validation failed: no rows were written. "
        "Send Event Hubs events before running this availableNow notebook."
    )

print("POC-03 Bronze/Silver validation PASSED.")
display(silver_df)
