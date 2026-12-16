# 04 — Kịch Bản Kiểm Thử & Danh Mục Minh Chứng Tuần 2

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Giai đoạn:** Tuần 2
- **AWS Region:** `us-east-1` (N. Virginia)

---

## 1. Ma trận kiểm thử chức năng và xử lý lỗi

Bảng dưới đây tổng hợp các kịch bản kiểm thử được sử dụng để đánh giá quá trình triển khai dịch vụ chuyển đổi tài liệu trên AWS.

| Mã TC | Kịch bản kiểm thử | Đầu vào / Thao tác | Kết quả ghi nhận | Trạng thái |
|:---:|---|---|---|:---:|
| **TC-01** | Kiểm thử luồng sự kiện S3 → SQS → Worker (`test-001`) | Tải tệp `4.docx` lên `input/pdf/test-001/4.docx`. | Worker nhận sự kiện từ SQS và thực hiện chuyển đổi. Kết quả đầu ra gồm `4.pdf`, `status.json` và `timing.json`. Thời gian xử lý được ghi nhận trong `timing.json`. | Đạt |
| **TC-02** | Kiểm thử truy vấn `file_id` không tồn tại qua API Gateway | Gửi yêu cầu `GET /result/{file_id}` với mã định danh không tồn tại. | API trả về `HTTP 404 Not Found` cùng thông báo lỗi `file_id not found`. | Đạt |
| **TC-03** | Kiểm thử khởi tạo phiên upload qua `POST /upload` | Gửi yêu cầu `POST /upload` với tên tệp `.docx` và `target_format = "pdf"`. | API tạo `file_id`, khởi tạo trạng thái `PROCESSING` và trả về Presigned PUT URL để tải tệp lên S3. | Đạt |
| **TC-04** | Kiểm thử toàn luồng End-to-End qua API Gateway | Thực hiện `POST /upload` → HTTP PUT tệp lên S3 → truy vấn `GET /result/{file_id}`. | Quá trình chuyển đổi hoàn tất, trạng thái chuyển từ `PROCESSING` sang `COMPLETED`; API trả về đường dẫn tải kết quả và thông tin thời gian xử lý. | Đạt |
| **TC-05** | Kiểm thử từ chối định dạng tệp hoặc định dạng đích không hợp lệ | Gửi tên tệp ngoài danh sách `.docx`, `.xlsx` hoặc `target_format` ngoài `pdf`, `png`, `jpg`. | API từ chối yêu cầu không hợp lệ và trả về `HTTP 400 Bad Request`. | Cần đối chiếu |
| **TC-06** | Kiểm thử cơ chế Retry và Dead Letter Queue (DLQ) | Gửi thông điệp có tệp không thể chuyển đổi để kiểm tra cơ chế nhận lại và chuyển thông điệp sang DLQ. | Khi vượt quá số lần nhận tối đa, thông điệp được chuyển sang DLQ. Lambda xử lý DLQ cập nhật trạng thái tệp thành `FAILED`. | Chưa xác nhận |

### Thông tin API Gateway

- **API:** `doc-conversion-api`
- **Base URL:** `https://0b07pk26wc.execute-api.us-east-1.amazonaws.com`
- **Route upload:** `POST /upload`
- **Route truy vấn kết quả:** `GET /result/{file_id}`
- **Stage:** `$default`
- **Deployment:** Auto-deploy

---

## 2. Danh mục ảnh minh chứng (`week_2/evidence/`)

### Nhóm 01 — Container Image và Amazon ECR

- `01-ecr-image-pushed.png` — Repository `doc-converter-lambda` hiển thị container image đã được đẩy lên Amazon ECR, bao gồm image tag và thông tin kích thước.

### Nhóm 02 — Triển khai và cấu hình AWS Lambda

- `02a-lambda-worker-overview.png` — Hàm `doc-converter-worker` triển khai từ Container Image và thông tin trigger SQS.
- `02b-lambda-worker-config.png` — Cấu hình tài nguyên của `doc-converter-worker` (Memory: 2048 MB, Timeout: 3 phút, Ephemeral storage: 1024 MB).
- `02c-lambda-api-runtime.png` — Hàm `doc-api-handler` sử dụng Python 3.12 và kiến trúc `x86_64`.
- `02d-lambda-api-config.png` — Cấu hình tài nguyên của `doc-api-handler` (Memory: 256 MB, Timeout: 30 giây, Ephemeral storage: 512 MB).
- `02e-lambda-dlq-overview.png` — Thông tin triển khai hàm `doc-dlq-handler` (chỉ sử dụng nếu đã triển khai thực tế).
- `02f-lambda-dlq-config-triggers.png` — Trigger SQS DLQ được gắn vào `doc-dlq-handler` (chỉ sử dụng nếu đã cấu hình thực tế).
- `02g-lambda-dlq-general-config.png` — Cấu hình tài nguyên của `doc-dlq-handler` (chỉ sử dụng nếu đã triển khai thực tế).

### Nhóm 03 — Cấu hình SQS Main Queue, DLQ và S3 Event Notification

- `03a-sqs-visibility-timeout-1080s.png` — Cấu hình Visibility timeout bằng 18 phút (1080 giây) trên `doc-conversion-queue-24110056`.
- `03b-sqs-lambda-trigger.png` — Liên kết SQS Main Queue với Lambda `doc-converter-worker`, trạng thái trigger Enabled.
- `03c-sqs-dlq-redrive-policy.png` — Cấu hình Redrive Policy trỏ đến `doc-conversion-dlq-24110056`, Maximum receives bằng 2.
- `03d-s3-event-notification.png` — Cấu hình S3 Event Notification `doc-upload-to-sqs`, theo dõi sự kiện tạo object với prefix `input/` và gửi thông điệp đến Main Queue.

### Nhóm 04 — Cấu hình Amazon API Gateway

- `04a-apigw-routes.png` — Hai route `POST /upload` và `GET /result/{file_id}` của API `doc-conversion-api`.
- `04b-apigw-stage-url.png` — Stage `$default` và Invoke URL của API Gateway.
- `04c-apigw-integrations.png` — Cấu hình tích hợp Lambda Proxy, Payload format version 2.0 và Timeout 30000 ms.

### Nhóm 05 — Kiểm thử luồng S3 → SQS → Worker (`test-001`)

- `05a-s3-input-test-001.png` — Tệp nguồn `4.docx` được tải lên đường dẫn `input/pdf/test-001/4.docx`.
- `05b-s3-output-test-001.png` — Các tệp đầu ra trong `output/test-001/`, gồm PDF, `status.json` và `timing.json`.
- `05c-s3-status-json-completed.png` — Nội dung `status.json` thể hiện trạng thái xử lý `COMPLETED`.
- `05d-s3-timing-json.png` — Nội dung `timing.json` ghi nhận thời gian tải xuống, chuyển đổi và tải kết quả lên S3.

### Nhóm 06 — Kiểm thử toàn luồng qua API Gateway (End-to-End)

- `06a-test-api-404-not-found.png` — Kiểm thử truy vấn `GET /result/{file_id}` với mã định danh không tồn tại, API trả về `404 Not Found`.
- `06b-test-api-upload-presigned.png` — Kiểm thử `POST /upload`, API trả về `file_id` và Presigned PUT URL.
- `06c-test-api-e2e-completed.png` — Kiểm thử toàn luồng bằng PowerShell: upload thành công với HTTP 200, truy vấn kết quả nhận trạng thái `COMPLETED` và `download_url`.
- `06d-s3-output-api-e2e.png` — Xác minh các tệp đầu ra của phiên API trên Amazon S3.

---

## 3. Tổng kết kiểm thử

Các kịch bản kiểm thử tập trung vào hai luồng chính:

1. **Luồng xử lý bất đồng bộ:** Tệp được tải lên Amazon S3, sự kiện tạo object được chuyển đến Amazon SQS và Lambda Worker thực hiện chuyển đổi tài liệu.
2. **Luồng xử lý thông qua API Gateway:** Người dùng khởi tạo phiên upload, tải tệp lên bằng Presigned URL và truy vấn trạng thái xử lý để nhận kết quả.

Kết quả kiểm thử được đối chiếu thông qua trạng thái lưu trên S3, các tệp đầu ra và thông tin thời gian xử lý.

Các kịch bản chưa có bằng chứng triển khai hoặc kiểm thử thực tế không được xem là đã hoàn thành. Danh mục ảnh minh chứng được sử dụng để đối chiếu với cấu hình AWS và kết quả kiểm thử tương ứng.