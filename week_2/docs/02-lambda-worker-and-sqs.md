
# 02 — Cấu Hình Converter Worker Lambda, SQS & DLQ

## 1. Cấu hình Converter Worker Lambda (`doc-converter-worker-24110056`)

| Thông số                             | Giá trị cấu hình                                                    | Lý do kỹ thuật                                                                                    |
| :------------------------------------- | :---------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------- |
| **Package Type**                 | Container Image (`doc-converter-lambda:v1`)                           | Đóng gói trọn bộ LibreOffice `24.8.4.2` + Poppler + Fonts                                     |
| **Execution Role**               | `LabRole`                                                             | Tuân thủ giới hạn quyền trong môi trường AWS Academy Lab                                     |
| **Memory (RAM)**                 | `2048 MB`                                                             | Đủ bộ nhớ cho LibreOffice xử lý bảng tính `.xlsx` nhiều sheet và render ảnh `150 DPI` |
| **Timeout**                      | `180 giây` (3 phút)                                                 | Đủ thời gian cold start container và convert tài liệu nhiều trang                             |
| **Ephemeral Storage (`/tmp`)** | `1024 MB`                                                             | Đủ không gian lưu file nguồn, profile tạm của LibreOffice và loạt ảnh từng trang          |
| **Environment Variables**        | `BUCKET_NAME = doc-conversion-24110056HOME = /tmp`, `TMPDIR = /tmp` | Định danh bucket tập trung và cấp quyền ghi profile tạm cho LibreOffice                       |

### Cơ chế xử lý và dọn dẹp trong `worker/app.py`

- **Tách metadata từ S3 Key:** Phân tích cấu trúc `input/{target_format}/{file_id}/{filename}`, kiểm tra whitelist phần mở rộng (`.docx`, `.xlsx`), định dạng đích (`pdf`, `png`, `jpg`) và chặn tệp rỗng (`0 bytes`).
- **Đo hiệu năng chi tiết (`timing.json`):** Sử dụng `time.perf_counter()` để ghi nhận chính xác thời gian `download`, `convert`, và `upload` theo đơn vị mili-giây (`ms`).
- **Dọn dẹp bộ nhớ tạm:** Khối `finally: shutil.rmtree(work_dir, ignore_errors=True)` đảm bảo xóa sạch `/tmp/{file_id}` ngay cả khi quá trình convert phát sinh lỗi.

## 2. Điều chỉnh SQS Main Queue & S3 Event Notification

### Khắc phục giới hạn từ Tuần 1: Visibility Timeout = `1080s`

- Ở Tuần 1, `VisibilityTimeout` mặc định là `300s`. Theo khuyến nghị của AWS Lambda đối với SQS Event Source Mapping, Visibility Timeout của hàng đợi phải đạt tối thiểu **6 lần Timeout của hàm Lambda** (`6 × 180s = 1080s`) để tránh SQS cấp phát lại message cho worker khác khi tác vụ đang xử lý.
- **Cấu hình Redrive Policy:** Giữ `maxReceiveCount = 2` trỏ tới `doc-conversion-dlq-24110056`. Nếu file hỏng hoặc đặt mật khẩu gây lỗi 2 lần liên tiếp, message tự động chuyển sang DLQ.

### SQS Access Policy (Giới hạn nguồn gửi từ S3)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowS3BucketSendMessage",
      "Effect": "Allow",
      "Principal": {
        "Service": "https://amazonaws.com"
      },
      "Action": "SQS:SendMessage",
      "Resource": "arn:aws:sqs:us-east-1:151055672046:doc-conversion-queue-24110056",
      "Condition": {
        "ArnLike": {
          "aws:SourceArn": "arn:aws:s3:::doc-conversion-24110056"
        },
        "StringEquals": {
          "aws:SourceAccount": "151055672046"
        }
      }
    }
  ]
}
```

### S3 Event Notification & Event Source Mapping

- **S3 Event Notification:** Kích hoạt trên sự kiện `s3:ObjectCreated:*` với bộ lọc **Prefix = `input/`**, đích đến là `doc-conversion-queue-24110056`.
- **Event Source Mapping (Main Queue → Worker):** Đặt **`BatchSize = 1`** để mỗi container Worker tập trung toàn bộ `2048 MB` RAM xử lý 1 tài liệu duy nhất.

## 3. Triển khai DLQ Handler Lambda (`doc-dlq-handler-24110056`)

- **Nguồn kích hoạt:** Event Source Mapping từ `doc-conversion-dlq-24110056` (`BatchSize = 1`).
- **Chức năng (`dlq/dlq_handler.py`):** Giải mã bản tin S3 trong SQS message body, trích xuất `file_id`, `filename`, `target_format` và ghi đè `output/{file_id}/status.json` với `status: "FAILED"` kèm `failed_at` (UTC).
