from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("smoke_merge").getOrCreate()
T = "lake.smoke.ping"

# Create new table
spark.sql("CREATE NAMESPACE IF NOT EXISTS lake.smoke")
spark.sql(f"DROP TABLE IF EXISTS {T}")
spark.sql(f"""
    CREATE TABLE {T} (event_id STRING, speed_kmh DOUBLE, event_ts TIMESTAMP)
    USING iceberg PARTITIONED BY (days(event_ts))
""")

# Generate 1.000 fake pings
spark.range(1000).selectExpr(
    "concat('e', id) AS event_id",
    "CAST(id % 60 AS DOUBLE) AS speed_kmh",
    "TIMESTAMP '2027-01-04 00:00:00' + make_interval(0, 0, 0, 0, 0, 0, id) AS event_ts",
).createOrReplaceTempView("src")

MERGE = f"""
    MERGE INTO {T} t USING src s ON t.event_id = s.event_id
    WHEN NOT MATCHED THEN INSERT *
"""
count = lambda: spark.table(T).count()

# Test 1: merge twice, check no duplicates
spark.sql(MERGE)
assert count() == 1000
spark.sql(MERGE)
assert count() == 1000, "MERGE lần hai đã tạo dòng trùng"

# Test 2: delete some rows, check snapshot
snap = spark.sql(
    f"SELECT snapshot_id FROM {T}.snapshots ORDER BY committed_at DESC LIMIT 1"
).first()[0]
spark.sql(f"DELETE FROM {T} WHERE speed_kmh < 30")
old = spark.sql(f"SELECT count(*) FROM {T} VERSION AS OF {snap}").first()[0]

print("now:", count(), "| old snapshot:", old)
assert count() < 1000 and old == 1000
print("SMOKE TEST OK")