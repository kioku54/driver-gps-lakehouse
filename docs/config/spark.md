# Spark

File config: `docker/spark/spark-defaults.conf`, `docker/spark/Dockerfile`

Phần service `spark` trong Compose nằm ở [docker-compose.md](docker-compose.md).

## `spark-defaults.conf`

Đây là cấu hình mặc định, được nạp mỗi lần chạy `spark-submit`, `spark-sql` hay `pyspark`. Nếu một config được đặt ở nhiều nơi, thứ tự ưu tiên từ cao xuống thấp là:

1. Đặt trong code (`SparkSession.builder.config(...)`)
2. Tham số `--conf` khi chạy lệnh
3. `spark-defaults.conf`

File này được copy vào image, nên mỗi lần sửa phải chạy lại `docker compose up -d --build`. Muốn thử nhanh một giá trị thì dùng `--conf`.

### Cách Spark chạy

| Config | Ý nghĩa |
| :--- | :--- |
| `spark.master = local[2]` | Chạy tất cả trong một tiến trình, tối đa 2 task song song. Không cần cluster |
| `spark.driver.memory = 2g` | Heap Java của tiến trình đó. Ở local mode, driver làm luôn việc của executor nên không cần đặt `spark.executor.memory` |
| `spark.sql.session.timeZone = UTC` | Múi giờ khi đọc, hiển thị và cắt ngày. Đặt UTC để kết quả không phụ thuộc vào máy chạy |

- `spark.driver.memory` phải đặt trong file này hoặc qua `--driver-memory`. Đặt trong code thì không có tác dụng vì lúc đó Java đã khởi động.
- `mem_limit` là 3 GB, lớn hơn 2 GB heap, vì Java và Python còn dùng thêm RAM ngoài heap.
- Với UTC, 0 giờ là 7 giờ sáng ở Việt Nam. Báo cáo theo ngày Việt Nam phải đổi múi giờ trước khi cắt ngày.

### Kết nối Iceberg

| Config | Ý nghĩa |
| :--- | :--- |
| `spark.sql.extensions` | Thêm các lệnh SQL riêng của Iceberg, như `ALTER TABLE ... ADD PARTITION FIELD`, `WRITE ORDERED BY`, tạo branch và tag |
| `spark.sql.catalog.lake` | Khai báo một catalog tên `lake`, do Iceberg xử lý. Bảng được gọi là `lake.<namespace>.<bảng>` |
| `spark.sql.catalog.lake.type = jdbc` | Catalog lưu trong một database, thay vì Hive hay REST |
| `spark.sql.catalog.lake.uri` | Địa chỉ database: `postgres` là tên service trong Compose, `iceberg` là tên database |
| `spark.sql.catalog.lake.jdbc.user`, `.jdbc.password` | Tài khoản, phải khớp `POSTGRES_USER` và `POSTGRES_PASSWORD` |
| `spark.sql.catalog.lake.warehouse = file:///warehouse` | Thư mục gốc chứa file dữ liệu và metadata. `file://` là ổ đĩa của container, được gắn volume `warehouse` |

- Tên `lake` xuất hiện ở hai chỗ không liên quan: tên catalog trong Spark và user Postgres. Đổi cái này không cần đổi cái kia.
- `lake` không phải catalog mặc định. Gọi bảng thiếu tiền tố `lake.` thì Spark tìm trong catalog có sẵn `spark_catalog`. Có thể chạy `USE lake` trước, hoặc đặt `spark.sql.defaultCatalog = lake`.
- Lệnh `CALL lake.system.rewrite_data_files(...)` để compaction là cú pháp có sẵn từ Spark 4, không đến từ `spark.sql.extensions`.

## Dockerfile

| Config | Ý nghĩa |
| :--- | :--- |
| `apache/spark:4.1.3-scala2.13-java17-python3-ubuntu` | Image gốc: Spark 4.1.3, Scala 2.13, Java 17, có Python để chạy PySpark |
| `iceberg-spark-runtime-4.1_2.13-1.12.0.jar` | Iceberg 1.12.0 cho Spark 4.1 và Scala 2.13. Hai số `4.1` và `2.13` phải khớp image gốc, sai một trong hai là lỗi |
| `postgresql-42.7.10.jar` | Driver JDBC để Java nói chuyện được với Postgres |
| `ADD --chmod=644 <url> /opt/spark/jars/` | Tải jar lúc build và cho mọi user quyền đọc. Spark tự nạp mọi jar trong thư mục này, không cần `--packages` |
| `COPY spark-defaults.conf /opt/spark/conf/` | Đưa cấu hình vào nơi Spark tự tìm |
| `USER root` rồi `USER spark` | Dùng root để cài, sau đó trả về user thường khi chạy |
| `mkdir -p /warehouse && chown spark:spark /warehouse` | Tạo thư mục dữ liệu và cho user `spark` quyền ghi |

Volume mới, còn trống sẽ nhận quyền sở hữu của thư mục trong image, nhờ vậy `chown` ở trên có tác dụng với volume `warehouse`. Volume đã có dữ liệu thì giữ quyền cũ.

Image chưa có connector Kafka. Job đọc Kafka bằng Spark sẽ cần thêm `spark-sql-kafka-0-10_2.13` đúng phiên bản Spark và các thư viện đi kèm.

## Lệnh hay dùng

`/opt/spark/bin` không nằm trong `PATH` nên phải gõ đường dẫn đầy đủ:

```bash
# Chạy một job
docker compose exec spark /opt/spark/bin/spark-submit /app/jobs/<tên-job>.py

# Mở SQL shell
docker compose exec spark /opt/spark/bin/spark-sql

# Kiểm tra kết nối catalog
docker compose exec spark /opt/spark/bin/spark-sql -e "SHOW NAMESPACES IN lake"
```
