# 04 — Kịch bản Kiểm thử và Danh mục Minh chứng Tuần 2

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Giai đoạn:** Tuần 2
- **AWS Region:** `us-east-1` (N. Virginia)

---

## 1. Ma trận kiểm thử chức năng và xử lý lỗi

Bảng dưới đây tổng hợp 6 kịch bản kiểm thử và mức độ xác nhận dựa trên evidence thực tế ghi nhận trong Week 2.

| Mã TC | Kịch bản kiểm thử | Đầu vào / Thao tác | Kết quả ghi nhận | Trạng thái |
|---|---|---|---|---|
| **TC-01** | Kiểm tra cấu hình luồng sự kiện S3 → SQS → Worker | Tải tài liệu lên S3, kiểm tra Event Notification, SQS Main Queue và Lambda Worker. | Evidence ghi nhận S3 Event Notification, SQS Main Queue và trigger của Worker. Có kết quả xử lý tài liệu được lưu trên S3. | Có evidence cấu hình và kết quả xử lý |
| **TC-02** | Kiểm thử truy vấn `file_id` không tồn tại qua API Gateway | Gửi yêu cầu `GET /result/{file_id}` với mã định danh không tồn tại. | API trả về HTTP 404 khi truy vấn `file_id` không tồn tại. Kết quả được ghi nhận trong ảnh `23-test-file-not-found.png`. | Đạt |
| **TC-03** | Kiểm thử upload bằng Presigned PUT URL | Sử dụng Presigned PUT URL để gửi tài liệu trực tiếp lên S3. | Ảnh kiểm thử ghi nhận thao tác upload trả về HTTP 200. | Đạt |
| **TC-04** | Kiểm thử luồng chuyển đổi và truy vấn kết quả | Upload tài liệu, chờ Worker xử lý và truy vấn kết quả qua API. | API trả trạng thái `COMPLETED`; có evidence về PDF đầu ra và thông tin timing. | Đạt |
| **TC-05** | Kiểm thử từ chối định dạng tệp hoặc định dạng đích không hợp lệ | Gửi tên tệp ngoài danh sách `.docx`, `.xlsx` hoặc `target_format` ngoài `pdf`, `png`, `jpg`. | Source code có logic kiểm tra định dạng đầu vào, nhưng chưa có evidence kiểm thử thực tế các trường hợp không hợp lệ. | Chưa xác nhận bằng kiểm thử |
| **TC-06** | Kiểm thử xử lý lỗi chuyển đổi, Retry và Dead Letter Queue (DLQ) | Upload tệp DOCX bị hỏng để kiểm tra khả năng phát hiện lỗi; đồng thời đối chiếu cấu hình Retry và DLQ. | Worker ghi nhận `CONVERSION_FAILED` trong CloudWatch và API trả trạng thái `FAILED`, được ghi nhận trong ảnh 24 và 25. Tuy nhiên, chưa có evidence xác nhận toàn bộ luồng Retry → DLQ → DLQ Handler hoạt động thành công. | Đạt một phần; DLQ chưa xác nhận |

**Lưu ý về trạng thái kiểm thử:**

- Có cấu hình AWS không đồng nghĩa với việc toàn bộ chức năng đã được kiểm thử thành công.
- TC-01 ghi nhận evidence về cấu hình luồng sự kiện và kết quả xử lý, không khẳng định đã có log chứng minh mọi lần S3 event đều được Worker nhận thành công.
- TC-02 đã có evidence API trả HTTP 404 đối với `file_id` không tồn tại.
- TC-05 chưa có ảnh kiểm thử thực tế cho các trường hợp định dạng không hợp lệ.
- TC-06 đã xác nhận được khả năng phát hiện tệp DOCX bị hỏng và cập nhật trạng thái `FAILED`. Phần Retry và DLQ end-to-end vẫn chưa được xác nhận.

## 2. Thông tin API Gateway

| Thuộc tính | Giá trị |
|---|---|
| API Name | `doc-conversion-api` |
| API Type | HTTP API |
| API ID | `0b07pk26wc` |
| Region | `us-east-1` |
| Stage | `$default` |
| Deployment | Auto-deploy |
| Invoke URL | `https://0b07pk26wc.execute-api.us-east-1.amazonaws.com` |

Các route:

| HTTP Method | Route | Chức năng |
|---|---|---|
| `POST` | `/upload` | Khởi tạo yêu cầu chuyển đổi và cấp Presigned PUT URL |
| `GET` | `/result/{file_id}` | Truy vấn trạng thái và lấy Presigned GET URL khi có kết quả |

## 3. Danh mục ảnh minh chứng (`week_2/evidence/`)

Danh mục dưới đây sử dụng tên file evidence của Week 2, được phân thành đúng 6 nhóm.

### Nhóm 01 — Amazon S3 và bảo mật

- [01-s3-bucket.png](../evidence/01-s3-bucket.png) — Thông tin bucket S3 được sử dụng trong dự án.
- [02-s3-security-properties.png](../evidence/02-s3-security-properties.png) — Các thuộc tính bảo mật của bucket S3.
- [03a-s3-folder-input-output.png](../evidence/03a-s3-folder-input-output.png) — Cấu trúc thư mục `input/` và `output/` trên S3.
- [03b-s3-uploaded-docx.png](../evidence/03b-s3-uploaded-docx.png) — Tệp DOCX được tải lên S3.
- [16-s3-block-public-access.png](../evidence/16-s3-block-public-access.png) — Cấu hình S3 Block Public Access.
- [17-s3-default-encryption.png](../evidence/17-s3-default-encryption.png) — Cấu hình S3 Default Encryption.

### Nhóm 02 — Amazon SQS và S3 Event Notification

- [03c-s3-event-notification.png](../evidence/03c-s3-event-notification.png) — Cấu hình S3 Event Notification để gửi sự kiện tạo object đến SQS.
- [04-sqs-queues-config.png](../evidence/04-sqs-queues-config.png) — Danh sách và cấu hình các SQS Queue.
- [05-sqs-monitoring.png](../evidence/05-sqs-monitoring.png) — Thông tin monitoring của SQS.
- [18-sqs-visibility-timeout-1080s.png](../evidence/18-sqs-visibility-timeout-1080s.png) — Visibility timeout của SQS được cấu hình 1080 giây.
- [19-sqs-redrive-policy.png](../evidence/19-sqs-redrive-policy.png) — Cấu hình Redrive Policy, DLQ và Maximum receives bằng 2.

### Nhóm 03 — Container Image và Amazon ECR

- [06-ecr-container-image.png](../evidence/06-ecr-container-image.png) — Container Image được lưu trong Amazon ECR.

### Nhóm 04 — Triển khai và cấu hình AWS Lambda

- [07-lambda-functions.png](../evidence/07-lambda-functions.png) — Danh sách các Lambda Function được triển khai trong dự án.
- [08-lambda-worker-config.png](../evidence/08-lambda-worker-config.png) — Cấu hình tài nguyên của `doc-converter-worker`, gồm Memory 2048 MB, Timeout 3 phút và Ephemeral storage 1024 MB.
- [09-lambda-worker-trigger.png](../evidence/09-lambda-worker-trigger.png) — Trigger SQS của `doc-converter-worker`.
- [11-api-lambda-runtime.png](../evidence/11-api-lambda-runtime.png) — Runtime và cấu hình Memory 256 MB của `doc-api-handler`.
- [20-lambda-dlq-handler-trigger.png](../evidence/20-lambda-dlq-handler-trigger.png) — Trigger DLQ của `doc-dig-handler`. Tại thời điểm chụp, trạng thái trigger hiển thị `Enabling`, không phải bằng chứng trigger đã hoạt động thành công.

### Nhóm 05 — Amazon API Gateway

- [10a-api-gateway-routes.png](../evidence/10a-api-gateway-routes.png) — Cấu hình API Gateway và route.
- [10b-api-gateway-routes.png](../evidence/10b-api-gateway-routes.png) — Thông tin route của API Gateway.
- [10c-api-gateway-routes.png](../evidence/10c-api-gateway-routes.png) — Cấu hình route, trong đó `POST /upload` chưa gắn authorizer tại thời điểm chụp.

### Nhóm 06 — Kiểm thử upload, chuyển đổi tài liệu và xử lý lỗi

- [12-test-upload.png](../evidence/12-test-upload.png) — Kiểm thử upload tài liệu bằng Presigned PUT URL, ghi nhận HTTP 200.
- [13-test-result.png](../evidence/13-test-result.png) — Kết quả truy vấn API, ghi nhận trạng thái `COMPLETED` và thông tin timing.
- [14-test-converted-pdf.png](../evidence/14-test-converted-pdf.png) — Tệp PDF đầu ra sau khi chuyển đổi.
- [15-test-original-vs-converted.png](../evidence/15-test-original-vs-converted.png) — Đối chiếu tài liệu nguồn và tài liệu sau chuyển đổi.
- [21-s3-output-files.png](../evidence/21-s3-output-files.png) — Các tệp kết quả được lưu trong thư mục output trên S3.
- [22-output-status-timing.png](../evidence/22-output-status-timing.png) — Thông tin trạng thái xử lý và timing của một lần chạy khác.
- [23-test-file-not-found.png](../evidence/23-test-api-404-not-found.png) — Kiểm thử truy vấn `file_id` không tồn tại, API trả về HTTP 404.
- [24-test-corrupt-file-cloudwatch.png](../evidence/24-test-corrupt-file-cloudwatch.png) — CloudWatch ghi nhận sự kiện `CONVERSION_FAILED` khi Worker xử lý tệp DOCX bị hỏng.
- [25-test-corrupt-file-api-failed.png](../evidence/25-test-corrupt-file-api-failed.png) — API trả trạng thái `FAILED` cùng thông báo lỗi tương ứng đối với tệp DOCX bị hỏng.

## 4. Số liệu kiểm thử ghi nhận

Evidence hiện có ghi nhận hai lần chạy với thông tin timing khác nhau. Không gộp số liệu của hai lần chạy thành một kết quả.

### 4.1. Lần chạy được ghi nhận trong API result

Theo ảnh [13-test-result.png](../evidence/13-test-result.png):

| Công đoạn | Thời gian |
|---|---:|
| Download | 152 ms |
| Convert | 2967 ms |
| Upload | 50 ms |
| **Tổng ba công đoạn** | **3169 ms** |

Tổng thời gian ba công đoạn:

`152 + 2967 + 50 = 3169 ms`.

### 4.2. Lần chạy được ghi nhận trong S3 output

Theo ảnh [22-output-status-timing.png](../evidence/22-output-status-timing.png):

| Công đoạn | Thời gian |
|---|---:|
| Download | 118 ms |
| Convert | 68869 ms |
| Upload | 84 ms |
| **Tổng ba công đoạn** | **69071 ms** |

Tổng thời gian ba công đoạn:

`118 + 68869 + 84 = 69071 ms`.

Hai bộ số liệu thuộc hai lần chạy khác nhau, không dùng thay thế cho nhau khi báo cáo kết quả kiểm thử.

### 4.3. Kết quả kiểm thử tệp DOCX bị hỏng

Một tệp DOCX không hợp lệ được upload lên hệ thống để kiểm tra khả năng phát hiện lỗi chuyển đổi.

Kết quả ghi nhận:

- S3 nhận tệp đầu vào thành công.
- Lambda Worker bắt đầu xử lý và ghi nhận sự kiện `CONVERSION_STARTED`.
- Worker ghi nhận `CONVERSION_FAILED` trong CloudWatch khi không tạo được PDF đầu ra.
- API `GET /result/{file_id}` trả về trạng thái `FAILED` cùng thông báo lỗi.
- File ID kiểm thử: `e76758e6-35b1-4669-ac22-04bc3b752c69`.

Thông báo lỗi API ghi nhận:

`LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported.`

Kết quả này xác nhận khả năng phát hiện lỗi chuyển đổi và phản ánh trạng thái thất bại qua API. Đây không phải bằng chứng xác nhận message đã được chuyển sang DLQ hoặc DLQ Handler đã xử lý thành công.

## 5. Tổng kết kiểm thử

Các evidence Week 2 ghi nhận những phần chính sau:

1. **Luồng xử lý bất đồng bộ:** Hệ thống có cấu hình S3 Event Notification, SQS Main Queue và Lambda Worker. Evidence cũng ghi nhận tài liệu đầu ra và thông tin trạng thái xử lý trên S3.
2. **Luồng xử lý thông qua API Gateway:** Client sử dụng Presigned PUT URL để tải tài liệu lên S3, sau đó truy vấn kết quả qua API. Evidence ghi nhận upload thành công, trạng thái `COMPLETED` và tệp PDF đầu ra.
3. **Kiểm thử truy vấn lỗi:** API trả HTTP 404 khi truy vấn `file_id` không tồn tại.
4. **Kiểm thử xử lý tệp hỏng:** Worker phát hiện lỗi chuyển đổi, ghi nhận `CONVERSION_FAILED` trong CloudWatch và API trả trạng thái `FAILED`.

Về xử lý lỗi và DLQ:

- Source code API có logic kiểm tra định dạng đầu vào, nhưng chưa có evidence kiểm thử thực tế cho các trường hợp định dạng không hợp lệ.
- SQS có cấu hình Visibility Timeout và Redrive Policy.
- Có Lambda DLQ Handler trigger được ghi nhận trong evidence, nhưng trạng thái tại thời điểm chụp là `Enabling`.
- Đã kiểm thử thành công việc phát hiện tệp DOCX bị hỏng và trả trạng thái `FAILED` qua API.
- Chưa có evidence xác nhận kiểm thử đầu-cuối thành công cho Retry → DLQ → DLQ Handler.

Do đó, các chức năng đã có kết quả kiểm thử thực tế được ghi nhận theo đúng evidence. Những chức năng chưa có bằng chứng kiểm thử đầu-cuối được ghi nhận là chưa xác nhận, không xem là kết quả triển khai đã hoàn thành.

Danh mục ảnh minh chứng trong tài liệu này được sử dụng để đối chiếu cấu hình AWS và kết quả kiểm thử tương ứng của Week 2.
