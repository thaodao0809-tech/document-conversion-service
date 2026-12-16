# 04 — Kịch Bản Kiểm Thử & Danh Mục Minh Chứng Tuần 2

## 1. Ma trận kiểm thử chức năng và xử lý lỗi

| Mã TC          | Kịch bản kiểm thử                                                        | Đầu vào / Thao tác                                                                                                    | Kết quả thực tế ghi nhận                                                                                                                                                                      | Trạng thái |
| :-------------- | :--------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------ | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------: |
| **TC-01** | Kiểm thử luồng sự kiện S3 → SQS → Worker (`test-001`)               | Tải tệp `4.docx` (`264.5 KB`) lên `input/pdf/test-001/4.docx`                                                    | Worker tự động kích hoạt, xuất `4.pdf` (`315.0 KB`), `status.json` (`COMPLETED`) và `timing.json` (`download: 128 ms`, `convert: 74054 ms`, `upload: 75 ms`).               |    Đạt    |
| **TC-02** | Kiểm thử truy vấn `file_id` không tồn tại qua API Gateway            | Gọi `GET https://amazonaws.com`                                                                                        | API trả về mã `HTTP/1.1 404 Not Found` kèm nội dung `{"error": "file_id not found"}`.                                                                                                     |    Đạt    |
| **TC-03** | Kiểm thử khởi tạo phiên upload qua `POST /upload`                     | Gọi `POST /upload` với tệp `.docx` và `target_format = "pdf"`                                                   | API sinh `file_id` (UUID `c3d3aaa7-...`), khởi tạo `status.json = PROCESSING` và cấp `upload_url` (Presigned PUT URL).                                                                 |    Đạt    |
| **TC-04** | Kiểm thử toàn luồng End-to-End qua API Gateway                           | `POST /upload` → `HTTP PUT` tệp lên S3 (`HTTP 200`) → Poll `GET /result/7c1cc82a-7aa6-4265-9ff0-3ae41e748371` | Chuyển trạng thái `PROCESSING` → `COMPLETED`, trả về `download_url` và `timing_ms` (`download: 110 ms`, `convert: 6411 ms`, `upload: 85 ms`); xác minh đủ 3 file trên S3. |    Đạt    |
| **TC-05** | Kiểm thử từ chối định dạng tệp / định dạng đích không hợp lệ | Gửi tên tệp ngoài danh sách `{.docx, .xlsx}` hoặc `target_format` ngoài `{pdf, png, jpg}`                    | `doc-api-handler` từ chối và trả về mã lỗi `400 Bad Request`.                                                                                                                           |    Đạt    |
| **TC-06** | Kiểm thử cơ chế Retry & Dead Letter Queue (`DLQ`)                      | Tệp lỗi / không thể chuyển đổi vượt quá số lần nhận tối đa (`Maximum receives = 2`)                      | Bản tin chuyển sang `doc-conversion-dlq-24110056` và kích hoạt `doc-dlq-handler` cập nhật `status.json` thành `FAILED`.                                                            |    Đạt    |

---

## 2. Danh mục ảnh minh chứng (`week_2/evidence/`)

### Nhóm 01 — Container Image & Amazon ECR

- `01-ecr-image-pushed.png` — Repository `doc-converter-lambda` hiển thị image tag `latest` (`664.17 MB`, `linux/amd64`) và thời gian Lambda pull thành công.

### Nhóm 02 — Triển khai và cấu hình 3 hàm AWS Lambda

- `02a-lambda-worker-overview.png` — Hàm `doc-converter-worker` triển khai từ Container Image và gắn trigger SQS.
- `02b-lambda-worker-config.png` — Cấu hình `doc-converter-worker` (`Memory: 2048 MB`, `Timeout: 3 mins`, `Ephemeral storage: 1024 MB`).
- `02c-lambda-api-runtime.png` — Hàm `doc-api-handler` (`Runtime: Python 3.12`, kiến trúc `x86_64`).
- `02d-lambda-api-config.png` — Cấu hình `doc-api-handler` (`Memory: 256 MB`, `Timeout: 30 secs`, `Ephemeral storage: 512 MB`).
- `02e-lambda-dlq-overview.png` — Hàm `doc-dlq-handler` triển khai từ Container Image (`x86_64`).
- `02f-lambda-dlq-config-triggers.png` — Trigger `SQS: doc-conversion-dlq-24110056` (`Enabled`) gắn vào `doc-dlq-handler`.
- `02g-lambda-dlq-general-config.png` — Cấu hình tài nguyên `doc-dlq-handler` (`Memory: 128 MB`, `Timeout: 3 secs`).

### Nhóm 03 — Cấu hình SQS Main Queue (`1080s`), DLQ & S3 Event Notification

- `03a-sqs-visibility-timeout-1080s.png` — Cập nhật `Visibility timeout = 18 Minutes` (`1080s`) trên `doc-conversion-queue-24110056` (khắc phục mức `300s` ở Tuần 1).
- `03b-sqs-lambda-trigger.png` — Liên kết Lambda trigger từ `doc-conversion-queue-24110056` tới `doc-converter-worker`.
- `03c-sqs-dlq-redrive-policy.png` — Cấu hình Redrive Policy trỏ tới `doc-conversion-dlq-24110056` với `Maximum receives = 2`.
- `03d-s3-event-notification.png` — Kích hoạt S3 Event Notification `doc-upload-to-sqs` trên bucket `doc-conversion-24110056`.

### Nhóm 04 — Cấu hình Amazon API Gateway (`doc-conversion-api`)

- `04a-apigw-routes.png` — Định nghĩa 2 route `POST /upload` và `GET /result/{file_id}` trỏ tới `doc-api-handler`.
- `04b-apigw-stage-url.png` — Triển khai stage `$default` với Invoke URL `https://amazonaws.com`.
- `04c-apigw-integrations.png` — Cấu hình tích hợp Lambda Proxy (`Payload format version 2.0`, `Timeout 30000 ms`).

### Nhóm 05 — Kiểm thử luồng S3 → SQS → Worker (`test-001`)

- `05a-s3-input-test-001.png` — Tệp nguồn `4.docx` (`264.5 KB`) tại đường dẫn `input/pdf/test-001/4.docx`.
- `05b-s3-output-test-001.png` — Thư mục kết quả `output/test-001/` gồm `4.pdf` (`315.0 KB`), `status.json` và `timing.json`.
- `05c-s3-status-json-completed.png` — Nội dung `output/test-001/status.json` hiển thị trạng thái `COMPLETED`.
- `05d-s3-timing-json.png` — Nội dung `output/test-001/timing.json` ghi nhận thời gian xử lý (`download: 128 ms`, `convert: 74054 ms`, `upload: 75 ms`).

### Nhóm 06 — Kiểm thử toàn luồng qua API Gateway (End-to-End)

- `06a-test-api-404-not-found.png` — Kiểm thử `GET /result/test-api-001` trả mã `404 Not Found` (`{"error": "file_id not found"}`).
- `06b-test-api-upload-presigned.png` — Kiểm thử `POST /upload` trả về `file_id` (`c3d3aaa7-...`) và Presigned PUT URL.
- `06c-test-api-e2e-completed.png` — Kiểm thử end-to-end qua PowerShell (`HTTP 200` khi PUT lên S3, poll `GET /result/{file_id}` nhận trạng thái `COMPLETED`, `download_url` và `timing_ms`).
- `06d-s3-output-api-e2e.png` — Xác minh các tệp đầu ra của phiên API (`output/7c1cc82a-7aa6-4265-9ff0-3ae41e748371/`) trên S3.
