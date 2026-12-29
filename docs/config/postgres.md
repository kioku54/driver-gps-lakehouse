# Postgres

File config: `docker-compose.yml`, service `postgres` (image `postgres:17`)

Postgres là nơi lưu **Iceberg catalog**: danh sách bảng và vị trí file metadata hiện tại của từng bảng. Dữ liệu của bảng nằm trong volume `warehouse`.

| Config | Ý nghĩa |
| :--- | :--- |
| `POSTGRES_USER: lake` | User được tạo lúc khởi tạo, có quyền superuser |
| `POSTGRES_PASSWORD: lake` | Mật khẩu của user đó |
| `POSTGRES_DB: iceberg` | Database được tạo lúc khởi tạo, dùng làm catalog |
| `ports: ["5432:5432"]` | Để kết nối từ laptop. Spark không dùng cổng này mà gọi `postgres:5432` trong mạng của Compose |
| `pg_data:/var/lib/postgresql/data` | Volume giữ database khi container bị xóa |
| `mem_limit: 512m` | Đủ dùng vì catalog rất nhỏ |
| `pg_isready -U lake -d iceberg` | Healthcheck. Spark chờ kết quả này rồi mới bật |

Mật khẩu `lake` đang ghi thẳng trong `docker-compose.yml` và `spark-defaults.conf`. Cách này chỉ hợp cho máy cá nhân.

## Đổi user, password hoặc database

Ba biến `POSTGRES_*` chỉ được đọc khi `pg_data` còn trống. Sửa chúng sau lần chạy đầu tiên **không có tác dụng** với database đã tạo.

Để đổi mật khẩu mà giữ dữ liệu:

1. Đổi trong Postgres:
   ```bash
   docker compose exec postgres psql -U lake -d iceberg \
     -c "ALTER USER lake PASSWORD '<mật-khẩu-mới>'"
   ```
2. Sửa `POSTGRES_PASSWORD` trong `docker-compose.yml` và `spark.sql.catalog.lake.jdbc.password` trong `spark-defaults.conf`.
3. Chạy `docker compose up -d --build`.

## Nâng phiên bản

Không đổi thẳng `postgres:17` thành `postgres:18`: bản major mới không đọc được dữ liệu của bản cũ, phải dump rồi restore. Image từ bản 18 cũng đổi nơi gắn volume thành `/var/lib/postgresql`.

## Xem catalog

```bash
docker compose exec postgres psql -U lake -d iceberg \
  -c "SELECT table_namespace, table_name, metadata_location FROM iceberg_tables"
```

Bảng `iceberg_tables` do Iceberg tạo khi Spark dùng catalog lần đầu. Trước đó lệnh này sẽ báo bảng không tồn tại.
