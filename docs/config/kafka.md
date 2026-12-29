# Kafka

File config: `docker-compose.yml`, service `kafka` (image `apache/kafka:4.2.0`)

## Quy tắc đặt tên biến

Image đổi biến môi trường thành config của Kafka: bỏ tiền tố `KAFKA_`, đổi `_` thành `.` và viết thường. Ví dụ `KAFKA_LOG_DIRS` thành `log.dirs`. Dùng tên sau để tra tài liệu Kafka.

## Vai trò của node

| Config | Ý nghĩa |
| :--- | :--- |
| `KAFKA_NODE_ID: 1` | Số định danh của node trong cluster, không được trùng |
| `KAFKA_PROCESS_ROLES: broker,controller` | Một node làm hai việc: broker lưu và phục vụ message, controller quản lý metadata (topic, partition, leader). Đây là chế độ KRaft, không cần ZooKeeper |
| `KAFKA_CONTROLLER_QUORUM_VOTERS: 1@localhost:9093` | Các controller có quyền bỏ phiếu bầu leader, dạng `id@host:port`. Ở đây chỉ có chính nó, nên số `1` phải trùng `KAFKA_NODE_ID` |

## Kết nối mạng

| Config | Ý nghĩa |
| :--- | :--- |
| `KAFKA_LISTENERS` | Kafka nghe ở cổng nào, dạng `TÊN://host:port`. Bỏ trống host (`HOST://:9092`) là nghe trên mọi địa chỉ mạng của container |
| `KAFKA_ADVERTISED_LISTENERS` | Địa chỉ Kafka báo lại cho client để kết nối tiếp |
| `KAFKA_LISTENER_SECURITY_PROTOCOL_MAP` | Mỗi listener dùng bảo mật gì. `PLAINTEXT` là không mã hóa, không xác thực, chỉ hợp cho máy cá nhân |
| `KAFKA_INTER_BROKER_LISTENER_NAME: INTERNAL` | Các broker nói chuyện với nhau qua listener nào |
| `KAFKA_CONTROLLER_LISTENER_NAMES: CONTROLLER` | Listener nào dành riêng cho controller |

`INTERNAL`, `HOST` và `CONTROLLER` là tên tự đặt. Mỗi listener dành cho một loại client:

| Listener | Cổng | Ai dùng | Địa chỉ kết nối |
| :--- | :--- | :--- | :--- |
| `INTERNAL` | 29092 | Container khác, ví dụ Spark | `kafka:29092` |
| `HOST` | 9092 | Chương trình chạy trên laptop | `localhost:9092` |
| `CONTROLLER` | 9093 | Nội bộ controller | Client không dùng |

### Vì sao cần hai listener cho client

Client kết nối Kafka theo hai bước:

1. Gọi tới địa chỉ `bootstrap.servers` để hỏi danh sách broker.
2. Kafka trả về địa chỉ trong `ADVERTISED_LISTENERS`, rồi client kết nối tới địa chỉ đó để đọc và ghi.

Địa chỉ ở bước 2 phải đúng từ phía client. Với laptop, `localhost` trỏ tới cổng 9092 đã mở. Với container Spark, `localhost` lại là chính container Spark. Vì vậy job Spark phải dùng `kafka:29092`.

## Số bản sao

Cluster chỉ có một broker nên các giá trị này phải là 1. Mặc định của Kafka là 3 bản sao và tối thiểu 2 bản đồng bộ, dành cho cluster nhiều broker.

| Config | Ý nghĩa |
| :--- | :--- |
| `KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1` | Số bản sao của topic nội bộ lưu vị trí đọc của consumer group |
| `KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 1` | Số bản sao của topic nội bộ lưu trạng thái transaction |
| `KAFKA_TRANSACTION_STATE_LOG_MIN_ISR: 1` | Số bản sao tối thiểu phải đồng bộ thì mới cho ghi vào topic transaction |

## Topic và lưu trữ

| Config | Ý nghĩa |
| :--- | :--- |
| `KAFKA_AUTO_CREATE_TOPICS_ENABLE: "false"` | Không tự tạo topic. Gõ sai tên sẽ báo lỗi thay vì âm thầm sinh topic mới |
| `KAFKA_LOG_DIRS: /var/lib/kafka/data` | Nơi lưu message. Phải trùng đường dẫn volume thì dữ liệu mới còn sau khi `down` |

"Log" ở đây là dữ liệu message, không phải log chương trình.

Thời gian giữ message chưa được cấu hình nên theo mặc định của Kafka là 7 ngày (`log.retention.hours=168`). Message cũ hơn sẽ bị xóa dần.

## Lệnh hay dùng

Vì đã tắt tự tạo topic, phải tạo topic trước khi ghi:

```bash
docker compose exec kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 \
  --create --topic <tên-topic> --partitions 3 --replication-factor 1

docker compose exec kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --list
```
