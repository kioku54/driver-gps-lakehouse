CREATE TABLE IF NOT EXISTS lake.bronze.raw_event (
  topic STRING, kafka_partition INT, kafka_offset BIGINT,
  msg_key STRING, payload STRING,
  kafka_ts TIMESTAMP, ingest_ts TIMESTAMP
) USING iceberg PARTITIONED BY (days(ingest_ts), topic);