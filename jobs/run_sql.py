import re
import sys
from pathlib import Path

from pyspark.sql import SparkSession

spark = SparkSession.builder.appName("run_sql").getOrCreate()

for path in sys.argv[1:]:
    text = re.sub(r"--.*", "", Path(path).read_text())
    for stmt in filter(None, (s.strip() for s in text.split(";"))):
        print(">>", " ".join(stmt.split())[:70])
        df = spark.sql(stmt)
        if df.columns:
            df.show(50, truncate=False)
    print("OK", path)