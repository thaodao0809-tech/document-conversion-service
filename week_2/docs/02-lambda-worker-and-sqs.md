# 02 — Cấu Hình Converter Worker Lambda, SQS & DLQ

## 1. Cấu hình Converter Worker Lambda

Converter Worker là thành phần thực hiện xử lý và chuyển đổi tài liệu. Hàm Lambda được triển khai bằng Container Image nhằm tích hợp môi trường LibreOffice, Poppler và các bộ font cần thiết.

| Thông số | Giá trị cấu hình | Lý do kỹ thuật |
|---|---|---|
| **Function Name** | `doc-converter-worker` | Lambda xử lý tài liệu được gửi từ SQS Main Queue. |
| **Package Type** | Container Image | Đóng gói LibreOffice `24.8.4.2`, Poppler và font Unicode. |
| **Execution Role** | `LabRole` | Sử dụng IAM Role được cung cấp trong AWS Academy Learner Lab. |
| **Memory (RAM)** | `2048 MB` | Cung cấp bộ nhớ cho LibreOffice xử lý tài liệu và chuyển đổi PDF sang ảnh. |
| **Timeout** | `180 giây` | Giới hạn thời gian thực thi cho mỗi lần xử lý. |
| **Ephemeral Storage (`/tmp`)** | `1024 MB` | Lưu tệp nguồn, LibreOffice profile và các tệp trung gian trong quá trình chuyển đổi. |
| **Environment Variables** | `BUCKET_NAME=doc-conversion-24110056`, `HOME=/tmp`, `TMPDIR=/tmp` | Xác định bucket lưu trữ và thư mục tạm có quyền ghi. |

### 1.1. Cơ chế xử lý trong `worker/app.py`

Converter Worker thực hiện các công việc chính:

- **Phân tích S3 Key:** Đọc cấu trúc `input/{target_format}/{file_id}/{filename}` để xác định định dạng đích, mã định danh tệp và tên tệp nguồn.
- **Kiểm tra định dạng:** Xác định phần mở rộng đầu vào được hỗ trợ (`.docx`, `.xlsx`) và định dạng đầu ra (`pdf`, `png`, `jpg`).
- **Kiểm tra dữ liệu:** Đọc thông tin đối tượng trên S3, kiểm tra kích thước và nội dung tệp trước khi thực hiện chuyển đổi.
- **Chuyển đổi tài liệu:** Sử dụng LibreOffice Headless để chuyển DOCX/XLSX sang PDF; sử dụng Poppler với công cụ `pdftoppm` để chuyển PDF thành ảnh khi định dạng đầu ra yêu cầu.
- **Đo hiệu năng:** Sử dụng `time.perf_counter()` để ghi nhận thời gian tải xuống (`download`), chuyển đổi (`convert`) và tải kết quả lên S3 (`upload`). Đơn vị ghi nhận là mili-giây (`ms`).
- **Dọn dẹp thư mục tạm:** Sử dụng khối `finally` kết hợp `shutil.rmtree(work_dir, ignore_errors=True)` để dọn dẹp thư mục làm việc sau khi xử lý.

Thông tin thời gian xử lý được lưu trong `output/{file_id}/timing.json`. Trạng thái xử lý được ghi nhận trong `output/{file_id}/status.json`.

## 2. Điều chỉnh SQS Main Queue và S3 Event Notification

### 2.1. Điều chỉnh Visibility Timeout

Trong Tuần 1, Main Queue được cấu hình Visibility Timeout là `300 giây`. Sang Tuần 2, thông số này được điều chỉnh thành `1080 giây` để phù hợp với thời gian thực thi của Worker Lambda.

| Thông số | Giá trị |
|---|---|
| Main Queue | `doc-conversion-queue-24110056` |
| Worker Timeout | `180 giây` |
| Visibility Timeout | `1080 giây` |
| Công thức | `6 × 180 = 1080 giây` |

Visibility Timeout được thiết lập bằng 6 lần thời gian timeout của Lambda. Cấu hình này giúp hạn chế việc một message xuất hiện trở lại trong hàng đợi khi Worker vẫn đang thực hiện xử lý.

### 2.2. Cấu hình Redrive Policy

Main Queue được cấu hình Dead Letter Queue (DLQ) để tiếp nhận các message không được xử lý thành công sau số lần nhận tối đa được thiết lập.

| Thông số | Giá trị |
|---|---|
| Main Queue | `doc-conversion-queue-24110056` |
| Dead Letter Queue | `doc-conversion-dlq-24110056` |
| Maximum Receives (`maxReceiveCount`) | `2` |

Khi message vượt quá số lần nhận cho phép mà vẫn không được xử lý thành công, Amazon SQS chuyển message sang DLQ theo Redrive Policy.

Cơ chế này giúp tách các message gặp lỗi nhiều lần khỏi Main Queue, hạn chế ảnh hưởng đến quá trình xử lý các tài liệu khác.

### 2.3. S3 Event Notification

Bucket `doc-conversion-24110056` được cấu hình Event Notification với các thông số:

- **Event Notification Name:** `doc-upload-to-sqs`
- **Event Type:** `s3:ObjectCreated:*`
- **Prefix Filter:** `input/`
- **Destination:** `doc-conversion-queue-24110056`

Khi có đối tượng mới được tạo trong khu vực `input/`, Amazon S3 gửi thông báo sự kiện đến Main Queue để kích hoạt quy trình xử lý bất đồng bộ.

### 2.4. SQS Event Source Mapping

Main Queue được kết nối với Lambda `doc-converter-worker` thông qua SQS Event Source Mapping.

Khi có message mới, Lambda nhận sự kiện từ SQS và thực hiện quy trình xử lý tài liệu.

Nếu quá trình xử lý hoàn tất, message được xác nhận theo cơ chế xử lý của Lambda Event Source Mapping. Nếu xử lý thất bại, message có thể được nhận lại theo cấu hình retry của SQS và Lambda.

Khi vượt quá số lần nhận tối đa, message được chuyển sang DLQ theo Redrive Policy.

## 3. Triển khai DLQ Handler Lambda

### 3.1. Cấu hình Lambda

| Thông số | Giá trị |
|---|---|
| Function Name | `doc-dlq-handler` |
| Execution Role | `LabRole` |
| Trigger | `doc-conversion-dlq-24110056` |
| Memory | `128 MB` |
| Timeout | `3 giây` |

DLQ Handler được kết nối với Dead Letter Queue thông qua SQS Event Source Mapping. Trigger đã được kiểm tra ở trạng thái `Enabled`.

### 3.2. Chức năng xử lý

Mã nguồn xử lý DLQ được tổ chức tại `week_2/dlq/dlq_handler.py`.

Hàm xử lý có nhiệm vụ:

- Đọc và giải mã nội dung message SQS.
- Phân tích thông tin sự kiện S3 để xác định tệp cần xử lý.
- Trích xuất các thông tin cần thiết như `file_id`, tên tệp và định dạng đích.
- Cập nhật `output/{file_id}/status.json` với trạng thái `FAILED` và thời điểm thất bại (`failed_at`) theo UTC khi xác định được thông tin tệp hợp lệ.
- Ghi nhận lỗi trong quá trình xử lý message để hỗ trợ kiểm tra và khắc phục sự cố.

### 3.3. Giới hạn kiểm thử

Trong phạm vi kiểm thử hiện tại, DLQ Handler đã được triển khai và trigger SQS ở trạng thái `Enabled`.

Tuy nhiên, chưa thực hiện kiểm thử đầu-cuối bằng cách cố ý đưa một message lỗi vào DLQ để xác minh toàn bộ quy trình cập nhật trạng thái `FAILED`.

Vì vậy, chưa kết luận chức năng xử lý thất bại thông qua DLQ Handler đã hoạt động thành công trong thực tế.