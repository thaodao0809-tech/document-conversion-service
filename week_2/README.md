# Tuần 2 — Đóng gói Container Worker, tích hợp S3 → SQS → Lambda và API Gateway

Tuần 2 tập trung triển khai lõi chuyển đổi tài liệu bằng Headless LibreOffice trong Lambda Container Image, xây dựng luồng xử lý bất đồng bộ qua Amazon S3 và SQS, đồng thời cung cấp API upload và truy xuất kết quả thông qua Amazon API Gateway.

Các tài nguyên nền tảng như S3, SQS và ECR đã được chuẩn bị trong tuần 1. Tuần 2 tiếp tục sử dụng các tài nguyên này để triển khai và kiểm thử chức năng trên AWS Learner Lab, region `us-east-1`.

## Kết quả triển khai trên AWS

### 1. Đóng gói Container Image và Amazon ECR

- Xây dựng `worker/Dockerfile` dựa trên base image `public.ecr.aws/lambda/python:3.12-x86_64`.
- Tích hợp LibreOffice phiên bản `24.8.4.2` từ gói RPM để thực hiện chuyển đổi tài liệu ở chế độ headless.
- Cài đặt `poppler-utils` để hỗ trợ chuyển đổi PDF thành hình ảnh thông qua công cụ `pdftoppm`, cùng các thư viện hệ thống và font Unicode cần thiết.
- Build và push Container Image lên Amazon ECR tại repository `doc-converter-lambda`.
- Kiểm tra phiên bản LibreOffice và các shared libraries trong container; không phát hiện thư viện dùng chung bị thiếu trong lần kiểm tra đã thực hiện.

### 2. Triển khai Converter Worker Lambda

Triển khai Lambda function `doc-converter-worker` sử dụng Container Image từ ECR và execution role `LabRole`.

Cấu hình chính:

| Thuộc tính | Giá trị |
|---|---|
| Memory | 2048 MB |
| Timeout | 180 giây |
| Ephemeral Storage | 1024 MB |
| Architecture | x86_64 |
| Execution role | `LabRole` |

Mã nguồn Worker tại `worker/app.py` thực hiện các công việc:

- Nhận thông điệp từ SQS và phân tích thông tin sự kiện S3.
- Tải tài liệu đầu vào về thư mục tạm trong Lambda.
- Sử dụng LibreOffice để chuyển đổi DOCX/XLSX sang PDF.
- Hỗ trợ bước chuyển đổi PDF sang các định dạng hình ảnh theo định dạng đầu ra được yêu cầu.
- Ghi kết quả và trạng thái xử lý lên S3.
- Ghi thời gian các công đoạn `download`, `convert`, `upload` vào `timing.json`.
- Cập nhật trạng thái xử lý trong `status.json`.
- Dọn dẹp dữ liệu tạm sau khi xử lý.

Các chức năng chuyển đổi được mô tả theo phạm vi triển khai của Worker. Trong tuần 2, kết quả kiểm thử đầu-cuối được xác nhận là DOCX sang PDF.

### 3. Tích hợp S3 Event Notification và SQS

Tiếp tục hoàn thiện luồng xử lý bất đồng bộ:

- Cấu hình S3 Event Notification với prefix `input/`.
- Sự kiện tạo đối tượng mới trong vùng input được chuyển đến SQS main queue `doc-conversion-queue-24110056`.
- Kết nối SQS main queue với Lambda `doc-converter-worker`.
- Điều chỉnh Visibility Timeout của SQS từ `300` giây lên `1080` giây, tương ứng 6 lần timeout 180 giây của Worker.
- Giữ cấu hình Dead-letter queue với `maxReceiveCount = 2`.

Việc điều chỉnh Visibility Timeout khắc phục điểm chưa phù hợp đã được ghi nhận trong báo cáo tuần 1. Giá trị mới giúp hạn chế trường hợp thông điệp được đưa trở lại hàng đợi trong khi Worker vẫn đang xử lý.

### 4. Triển khai DLQ Handler

Tạo Lambda function `doc-dlq-handler` và cấu hình SQS trigger với queue `doc-conversion-dlq-24110056`.

Mã nguồn xử lý DLQ được đặt tại `dlq/dlq_handler.py`. Chức năng được thiết kế để tiếp nhận thông điệp lỗi từ DLQ, xác định tác vụ liên quan và cập nhật trạng thái tương ứng thành `FAILED` trong `output/{file_id}/status.json`.

**Giới hạn kiểm thử:**

Trong tuần 2, đã hoàn thành triển khai Lambda và cấu hình trigger ở trạng thái Enabled. Chưa thực hiện kiểm thử đầu-cuối bằng thông điệp lỗi thực tế được chuyển vào DLQ. Vì vậy, chưa kết luận chức năng xử lý lỗi DLQ đã hoạt động thành công trên AWS.

### 5. Triển khai API Handler Lambda và API Gateway

Triển khai Lambda function `doc-api-handler` bằng Python 3.12, sử dụng mã nguồn `api/handler.py`.

Tạo HTTP API Gateway `doc-conversion-api`, kết nối hai route đến cùng Lambda API Handler:

| Method | Endpoint | Chức năng |
|---|---|---|
| POST | `/upload` | Tiếp nhận thông tin file, kiểm tra phần mở rộng, tạo `file_id`, khởi tạo trạng thái `PROCESSING` và cấp Presigned PUT URL. |
| GET | `/result/{file_id}` | Truy vấn trạng thái xử lý, trả về Presigned GET URL khi hoàn thành và thông tin thời gian trong `timing_ms`. |

Presigned PUT URL được cấp tại endpoint `/upload` có thời hạn 300 giây. Client sử dụng URL này để upload file trực tiếp lên S3 bằng PUT request.

Sau khi S3 nhận file, sự kiện ObjectCreated kích hoạt luồng S3 → SQS → Worker. Client sử dụng endpoint `/result/{file_id}` để truy vấn trạng thái và nhận đường dẫn tải kết quả khi quá trình chuyển đổi hoàn tất.

## Kết quả kiểm thử

### 1. Kiểm thử chuyển đổi trực tiếp qua S3

Đã upload file DOCX lên prefix `input/` và xác nhận Worker xử lý thành công.

Kết quả được ghi tại `output/test-001/`, gồm:

- File PDF đầu ra.
- `status.json` với trạng thái `COMPLETED`.
- `timing.json` ghi nhận thời gian xử lý.

### 2. Kiểm thử tích hợp đầu-cuối qua API Gateway

Đã thực hiện kiểm thử thực tế theo luồng:

`POST /upload` → Presigned PUT URL → S3 → S3 Event Notification → SQS → Converter Worker → S3 Output → `GET /result/{file_id}`.

Kết quả kiểm thử với file `4.docx`:

| Thông tin | Kết quả |
|---|---|
| File đầu vào | `4.docx` |
| Định dạng đầu ra | PDF |
| HTTP PUT upload | `200 OK` |
| Trạng thái xử lý | `COMPLETED` |
| Thời gian download | 110 ms |
| Thời gian convert | 6411 ms |
| Thời gian upload kết quả | 85 ms |
| Tổng thời gian ba công đoạn | 6606 ms (~6,6 giây) |

Tổng thời gian ba công đoạn được tính như sau:

`110 + 6411 + 85 = 6606 ms`

API `GET /result/{file_id}` trả về trạng thái `COMPLETED`, download URL và `timing_ms`. File PDF cùng các file trạng thái được lưu trong prefix `output/{file_id}/` của S3.

Các số liệu thời gian trên cần được đối chiếu với `timing.json` của đúng lần kiểm thử được sử dụng làm minh chứng.

**Phạm vi kiểm thử đã xác nhận:**

- DOCX → PDF qua API Gateway và toàn bộ pipeline AWS.
- Upload trực tiếp lên S3 và kích hoạt xử lý thông qua S3 Event Notification.
- Worker hoàn tất chuyển đổi và ghi kết quả lên S3.
- API truy vấn được trạng thái `COMPLETED` và cung cấp đường dẫn tải kết quả.

Các trường hợp XLSX, PNG, JPG, file nhiều trang, file lỗi hoặc có mật khẩu chưa được xác nhận bằng kết quả kiểm thử trong tuần 2. Chức năng xử lý DLQ cũng chưa được kiểm thử đầu-cuối bằng thông điệp lỗi thực tế.

## Sơ đồ kiến trúc tuần 2

![Kiến trúc luồng xử lý tuần 2](./diagrams/architecture_week2.drawio.png)

## Tài liệu và mã nguồn

- [Nguồn dữ liệu và giao thức hệ thống](../docs/data-sources.md)
- [Kế hoạch tuần 2](./docs/00-plan.md)
- [Đóng gói Container Image và Amazon ECR](./docs/01-container-and-ecr.md)
- [Cấu hình Converter Worker Lambda, SQS và DLQ](./docs/02-lambda-worker-and-sqs.md)
- [Đặc tả API Gateway và API Handler Lambda](./docs/03-api-gateway-and-endpoints.md)
- [Kịch bản kiểm thử và danh mục minh chứng](./docs/04-testing-and-evidence.md)
- [Phân công, mốc thời gian và khai báo AI](./docs/05-week2-assignment-and-time.md)
- [Kế hoạch tuần 3](./docs/06-week3-plan.md)
- [API Handler](./api/handler.py)
- [Converter Worker](./worker/app.py)
- [DLQ Handler](./dlq/dlq_handler.py)
- [Dockerfile](./worker/Dockerfile)
- [Ảnh minh chứng](./evidence/)
- [Worklog tuần 2](./docs/worklog.csv)

## Phân công và thời lượng tuần 2

- **Người thực hiện:** Đào Nguyên Phương Thảo — MSSV `24110056`.
- **Tổng thời lượng:** `10.5 giờ`, theo phân bổ công việc trong `docs/worklog.csv`.

Thời gian được phân bổ cho các nhóm công việc:

| Công việc | Thời lượng |
|---|---:|
| Đóng gói Dockerfile và push ECR | 2.5 giờ |
| Triển khai Converter Worker Lambda và kiểm tra xử lý | 2.5 giờ |
| Cấu hình SQS, S3 Event Notification và DLQ Handler | 2.0 giờ |
| Phát triển API Handler và tích hợp API Gateway | 2.0 giờ |
| Kiểm thử tích hợp đầu-cuối và hoàn thiện tài liệu | 1.5 giờ |
| **Tổng cộng** | **10.5 giờ** |

Chi tiết từng phiên làm việc được ghi trong `docs/worklog.csv`.

## Khai báo sử dụng công cụ AI

- **Công cụ sử dụng:** ChatGPT.
- **Phần AI hỗ trợ:** Tra cứu và tham khảo cách cài đặt thư viện hệ thống, font Unicode trên Amazon Linux 2023; hỗ trợ rà soát lỗi trong quá trình phát triển Dockerfile và xử lý thông điệp sự kiện S3/SQS; hỗ trợ rà soát mã nguồn và cấu trúc tài liệu.
- **Phần sinh viên tự thực hiện:** Thiết kế và điều chỉnh luồng xử lý; triển khai, cấu hình tài nguyên trên AWS Learner Lab; thực hiện build và push Container Image; viết, chỉnh sửa và kiểm tra mã nguồn; chạy các bài kiểm thử thực tế và đối chiếu kết quả trên AWS.

Sinh viên chịu trách nhiệm hiểu và giải thích các cấu hình, mã nguồn và kết quả triển khai khi được yêu cầu.

## Kế hoạch tuần 3

Các công việc dự kiến trong tuần 3:

- Thiết lập CloudWatch Dashboard và Alarms để giám sát Lambda, SQS và DLQ.
- Hoàn thiện tích hợp và tăng cường khả năng theo dõi lỗi.
- Xây dựng hoặc hoàn thiện IaC phù hợp với giới hạn AWS Learner Lab.
- Đo và phân tích hiệu năng theo kích thước và định dạng tài liệu.
- Kiểm tra bảo mật, quyền truy cập và các trường hợp lỗi còn thiếu.