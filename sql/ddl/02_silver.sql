CREATE TABLE IF NOT EXISTS lake.silver.location_ping (
  event_id STRING NOT NULL, driver_id STRING NOT NULL, trip_id STRING,
  lat DOUBLE, lon DOUBLE, h3_r8 STRING,
  speed_kmh DOUBLE, accuracy_m DOUBLE, driver_status STRING,
  event_ts TIMESTAMP, kafka_ts TIMESTAMP, ingest_ts TIMESTAMP
) USING iceberg PARTITIONED BY (days(event_ts));

CREATE TABLE IF NOT EXISTS lake.silver.trip_event (
  event_id STRING NOT NULL, trip_id STRING NOT NULL,
  event_type STRING,  -- REQUESTED, ACCEPTED, PICKED_UP, COMPLETED, CANCELLED
  driver_id STRING, customer_id STRING,
  lat DOUBLE, lon DOUBLE, h3_r8 STRING, fare_vnd BIGINT,
  event_ts TIMESTAMP, kafka_ts TIMESTAMP, ingest_ts TIMESTAMP
) USING iceberg PARTITIONED BY (days(event_ts));

CREATE TABLE IF NOT EXISTS lake.silver.driver_change (
  event_id STRING NOT NULL, driver_id STRING NOT NULL,
  vehicle_type STRING, tier STRING, home_city STRING,
  event_ts TIMESTAMP, ingest_ts TIMESTAMP
) USING iceberg;

CREATE TABLE IF NOT EXISTS lake.silver.quarantine (
  topic STRING, kafka_partition INT, kafka_offset BIGINT,
  payload STRING, reason STRING, ingest_ts TIMESTAMP
) USING iceberg PARTITIONED BY (days(ingest_ts));