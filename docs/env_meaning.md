
## Kafka: vai trò của node

| env | Ý nghĩa |
| :--- | :---: |
| `KAFKA_NODE_ID: 1` | Số định danh của node này trong cluster |
| `KAFKA_PROCESS_ROLES: broker,controller` | Một node làm hai việc: broker lưu và phục vụ message, controller quản lý metadata (topic, partition, leader). Đây là chế độ KRaft, không cần ZooKeeper |
| `CONTROLLER_QUORUM_VOTERS: 1@localhost:9093`|Danh sách controller được bầu, dạng id@host:port. Ở đây chỉ có chính nó|

## Kafka: kết nối mạng

| env | Ý nghĩa |
| :--- | :---: |
| `LISTENERS` | Kafka mở cổng nào để nghe. ://:9092 là nghe trên mọi địa chỉ mạng|
| `ADVERTISED_LISTENERS` | Địa chỉ Kafka báo lại cho client để kết nối tiếp|
| `LISTENER_SECURITY_PROTOCOL_MAP`| - Mỗi listener dùng bảo mật gì.
- PLAINTEXT là không mã hóa, chỉ hợp cho máy cá nhân|
| `INTER_BROKER_LISTENER_NAME: INTERNAL`| Các broker nói chuyện với nhau qua listener nào|
| `CONTROLLER_LISTENER_NAMES: CONTROLLER`| Listener nào dành riêng cho controller|

## Kafka: số bản sao và lưu trữ

| env | Ý nghĩa |
| :--- | :---: |
| `OFFSETS_TOPIC_REPLICATION_FACTOR: 1`| Số bản sao của topic nội bộ lưu vị trí đọc của consumer|
| `TRANSACTION_STATE_LOG_REPLICATION_FACTOR: 1`| Số bản sao của topic nội bộ lưu trạng thái transaction|
| `TRANSACTION_STATE_LOG_MIN_ISR: 1`| Số bản sao tối thiểu phải đồng bộ thì mới cho ghi vào topic trên|
| `AUTO_CREATE_TOPICS_ENABLE: "false"`| Không tự tạo topic. Gõ sai tên sẽ báo lỗi thay vì âm thầm sinh topic mới|
| `LOG_DIRS` | Nơi lưu message; phải trùng với đường dẫn volume thì dữ liệu mới còn sau khi down|

- `COMPOSE_PROFILES=core`: tự bật các service thuộc profile core, để không phải gõ --profile core mỗi lần
