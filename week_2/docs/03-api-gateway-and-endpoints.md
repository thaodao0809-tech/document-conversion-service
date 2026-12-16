
# 03 — Đặc Tả API Gateway & API Handler Lambda

## 1. Kiến trúc giao tiếp qua S3 Presigned URLs

Hệ thống sử dụng mô hình **S3 Presigned URL** để truyền tệp trực tiếp giữa Client và S3, tránh giới hạn payload `10 MB` của API Gateway:

1. Client gửi metadata lên `POST /upload` để nhận **Presigned PUT URL** (hết hạn sau `300 giây`).
2. Client tải tệp trực tiếp lên S3 qua URL được cấp (hỗ trợ tệp lên đến `20 MB`).
3. Client kiểm tra tiến độ và nhận **Presigned GET URL** qua `GET /result/{file_id}`.

## 2. Đặc tả chi tiết các Endpoint

### Endpoint 1: `POST /upload`

- **Request Body (JSON):**

```json
{
  "filename": "bao-cao-thuc-tap.docx",
  "target_format": "pdf"
}
```

- **Validation Rules:**
  - `filename` không rỗng và có đuôi thuộc `{".docx", ".xlsx"}`.
  - `target_format` thuộc `{"pdf", "png", "jpg"}`.
- **Side Effect trên S3:** Khởi tạo ngay tệp `output/{file_id}/status.json` với trạng thái `"PROCESSING"`.
- **Response `200 OK`:**

```json
{
  "file_id": "9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "upload_url": "https://amazonaws.com?...",
  "expires_in": 300
}
```

- **Response `400 Bad Request`:** Trả về thông báo lỗi JSON nếu sai định dạng tệp đầu vào hoặc định dạng đích.

### Endpoint 2: `GET /result/{file_id}`

- **Trường hợp 1 — Đang xử lý (`PROCESSING`):**

```json
{
  "file_id": "9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "status": "PROCESSING",
  "filename": "bao-cao-thuc-tap.docx",
  "target_format": "pdf"
}
```

- **Trường hợp 2 — Hoàn tất (`COMPLETED` - 1 tệp kết quả như PDF):**

```json
{
  "file_id": "9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "status": "COMPLETED",
  "download_url": "https://amazonaws.com?...",
  "timing_ms": {
    "download": 84,
    "convert": 1420,
    "upload": 115
  }
}
```

- **Trường hợp 3 — Hoàn tất (`COMPLETED` - Nhiều trang ảnh PNG/JPG):** `download_url` trả về mảng danh sách URL tương ứng từng trang (`page-1.png`, `page-2.png`, ...).
- **Trường hợp 4 — Thất bại (`FAILED` - Đã qua DLQ Handler):**

```json
{
  "file_id": "9f8e7d6c-5b4a-3210-fedc-ba9876543210",
  "status": "FAILED",
  "filename": "corrupt-file.docx",
  "target_format": "pdf",
  "error": "Conversion failed after max retries and moved to DLQ.",
  "failed_at": "2026-12-16T14:25:10.123456+00:00"
}
```

- **Trường hợp 5 — Không tồn tại (`404 Not Found`):** Khi `file_id` không có trong S3 (`NoSuchKey`).
