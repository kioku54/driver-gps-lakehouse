# Giải thích config

Mỗi file giải thích một nhóm config: giá trị đang dùng, ý nghĩa và lý do chọn.

| Doc | File config tương ứng | Nội dung |
| :--- | :--- | :--- |
| [docker-compose.md](docker-compose.md) | `docker-compose.yml`, `.env` | Profile, port, volume, healthcheck, giới hạn RAM |
| [kafka.md](kafka.md) | `docker-compose.yml` (service `kafka`) | KRaft, listener, số bản sao, lưu trữ |
| [postgres.md](postgres.md) | `docker-compose.yml` (service `postgres`) | Database chứa Iceberg catalog |
| [spark.md](spark.md) | `docker/spark/` | `spark-defaults.conf`, kết nối Iceberg, Dockerfile |

## Các service liên quan với nhau thế nào

- **Kafka** nhận và giữ message.
- **Spark** chạy job, đọc và ghi bảng Iceberg.
- **Postgres** lưu Iceberg catalog: có những bảng nào và metadata hiện tại của từng bảng nằm ở đâu. Nó không chứa dữ liệu của bảng.
- **Volume `warehouse`** chứa file dữ liệu và metadata của các bảng.

## Những giá trị phải khớp nhau

Sửa một bên thì phải sửa bên còn lại.

| Giá trị | Nơi khai báo | Phải khớp với |
| :--- | :--- | :--- |
| User và password Postgres | `POSTGRES_USER`, `POSTGRES_PASSWORD` | `spark.sql.catalog.lake.jdbc.user`, `.jdbc.password` |
| Tên database | `POSTGRES_DB` | Phần cuối của `spark.sql.catalog.lake.uri` |
| User và database trong healthcheck | `pg_isready -U lake -d iceberg` | `POSTGRES_USER`, `POSTGRES_DB` |
| Thư mục warehouse | `spark.sql.catalog.lake.warehouse` | Volume `warehouse:/warehouse` và `mkdir`/`chown` trong Dockerfile |
| Thư mục dữ liệu Kafka | `KAFKA_LOG_DIRS` | Volume `kafka_data:/var/lib/kafka/data` |
| RAM của Spark | `spark.driver.memory` | Phải nhỏ hơn `mem_limit` của service `spark` |
| Phiên bản Spark và Scala | Image `apache/spark` trong Dockerfile | Tên file jar `iceberg-spark-runtime-<spark>_<scala>` |

## Sửa config xong phải làm gì

| Sửa ở đâu | Cách áp dụng |
| :--- | :--- |
| `docker-compose.yml`, `.env` | `docker compose up -d` |
| `docker/spark/Dockerfile`, `spark-defaults.conf` | `docker compose up -d --build` |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Chỉ có tác dụng khi volume còn trống, xem [postgres.md](postgres.md) |
| Code trong `jobs/`, `sql/` | Không cần làm gì, lần chạy job sau sẽ dùng code mới |
