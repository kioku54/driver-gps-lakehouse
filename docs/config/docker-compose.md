# Docker Compose

File config: `docker-compose.yml`, `.env`

## Biến môi trường trong `.env`

Compose tự đọc `.env` nằm cùng thư mục với `docker-compose.yml`. File này không commit lên git; `.env.example` là bản mẫu để copy.

| Config | Ý nghĩa |
| :--- | :--- |
| `COMPOSE_PROFILES=core` | Tự bật các service thuộc profile `core`, không phải gõ `--profile core` mỗi lần |

Service có khai báo `profiles` chỉ chạy khi profile đó được bật. Cả ba service đều thuộc `core`, nên nếu thiếu `.env` thì `docker compose up` sẽ không có service nào để chạy.

## Config dùng chung cho các service

| Config | Ý nghĩa |
| :--- | :--- |
| `image` | Dùng image có sẵn. Ghi rõ phiên bản để máy nào cũng chạy giống nhau |
| `build: ./docker/spark` | Tự build image từ Dockerfile trong thư mục đó |
| `ports: ["9092:9092"]` | Dạng `cổng trên laptop:cổng trong container`. Chỉ cần khi truy cập từ laptop; các container gọi nhau qua tên service |
| `volumes` | Gắn nơi lưu trữ vào container, xem phần dưới |
| `mem_limit` | RAM tối đa của container. Vượt quá thì tiến trình bên trong có thể bị kill (exit code 137) |
| `healthcheck` | Lệnh Docker chạy định kỳ để biết service đã sẵn sàng chưa |

Giới hạn RAM hiện tại là Kafka 1 GB, Postgres 512 MB và Spark 3 GB, tổng 4,5 GB. Docker Desktop cần được cấp nhiều hơn mức này.

`ports` không ghi địa chỉ thì mở trên mọi địa chỉ mạng của laptop, nên máy khác cùng mạng có thể truy cập được. Muốn chỉ dùng trên laptop thì ghi `"127.0.0.1:9092:9092"`.

## Healthcheck

| Config | Ý nghĩa |
| :--- | :--- |
| `test` | Lệnh kiểm tra. Exit code 0 là khỏe |
| `interval` | Khoảng cách giữa các lần kiểm tra |
| `timeout` | Lệnh chạy quá thời gian này thì tính là thất bại. Mặc định 30s |
| `retries` | Thất bại liên tiếp bao nhiêu lần thì chuyển sang `unhealthy` |

| Service | Kiểm tra điều gì |
| :--- | :--- |
| `kafka` | Liệt kê được topic, tức là broker đã trả lời client |
| `postgres` | `pg_isready`: Postgres đã nhận kết nối |
| `spark` | `test -w /warehouse`: user `spark` ghi được vào thư mục dữ liệu |

`unhealthy` chỉ là trạng thái, Docker không tự khởi động lại container.

## Service `spark`

| Config | Ý nghĩa |
| :--- | :--- |
| `command: ["sleep", "infinity"]` | Giữ container sống để `exec` vào chạy job |
| `depends_on ... service_healthy` | Chờ Postgres healthy rồi mới bật, vì Spark cần catalog trong đó |
| `warehouse:/warehouse` | Volume giữ dữ liệu bảng khi container bị xóa |
| `./jobs:/app/jobs:ro` | Đưa code trên laptop vào container, sửa là dùng được ngay. `ro` là chỉ đọc |
| `./sql:/app/sql:ro` | Tương tự, cho các file SQL |
| `mem_limit: 3g` | Phải lớn hơn `spark.driver.memory`, xem [spark.md](spark.md) |

Spark không chờ Kafka. Job đọc Kafka cần Kafka đã healthy trước khi chạy.

## Volume

| Volume | Chứa gì |
| :--- | :--- |
| `kafka_data` | Message và metadata của Kafka |
| `pg_data` | Database Postgres, gồm Iceberg catalog |
| `warehouse` | File dữ liệu và metadata của bảng Iceberg |

- `docker compose down` xóa container nhưng giữ volume.
- `docker compose down -v` xóa cả volume, tức là **mất toàn bộ dữ liệu**.
- `pg_data` và `warehouse` phải đi cùng nhau. Chỉ xóa `pg_data` thì file vẫn còn nhưng Spark không thấy bảng nào; chỉ xóa `warehouse` thì catalog trỏ tới file không tồn tại.

## Kiểm tra và xử lý lỗi

```bash
docker compose config --quiet   # Kiểm tra cú pháp, không in gì là hợp lệ
docker compose ps               # Xem trạng thái và health
docker compose logs -f kafka    # Xem log một service
```

| Lỗi | Nguyên nhân |
| :--- | :--- |
| `additional properties 'spark' not allowed` | Service bị thụt lề sai nên nằm ngoài `services:`. Tên service phải lùi vào 2 dấu cách |
| `no service selected` | Chưa bật profile, thường do thiếu `.env` |
| `port is already allocated` | Cổng trên laptop đang bị chương trình khác dùng |
