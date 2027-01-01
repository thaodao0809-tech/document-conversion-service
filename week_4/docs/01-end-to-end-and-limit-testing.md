# 01 — Kiểm thử tổng thể và đánh giá giới hạn (`≤ 20 MB`)

## 1. Mục tiêu và điều kiện biên

- Xác minh toàn bộ luồng đầu-cuối: `API Gateway (POST /upload) → Lambda Presigned PUT (300s) → S3 (input/) → SQS (visibility 1080s, maxReceive 2, DLQ) → Converter Worker Lambda (Container 2048 MB, timeout 180s, LibreOffice) → S3 (output/) → GET /result/{file_id}`.
- Kiểm thử trong phạm vi dung lượng đề bài (`≤ 20 MB`). Đây là giới hạn kiểm thử; mã nguồn hiện chưa tự động từ chối tệp vượt `20 MB`.
- Xác nhận hiển thị tiếng Việt Unicode (font cài trong container image) và cơ chế bắt lỗi tệp hỏng.

## 2. Bảng kết quả kiểm thử tổng thể (31/12/2026)

| Mã TC  | Kịch bản                                   | Tệp đầu vào                                 | `file_id`                              | `download` / `convert` / `upload` (`ms`) | Tổng chờ API (`WallMs`) | Trạng thái |
| :------ | :------------------------------------------- | :---------------------------------------------- | :--------------------------------------- | :----------------------------------------------: | :-------------------------: | :-----------: |
| W4-TC01 | `DOCX → PDF` (có dấu tiếng Việt)      | `real.docx`                                   | `709f66c2-27ad-49fc-a08a-19c7577f43b7` |           `101` / `2602` / `41`           |          `6645`          | `COMPLETED` |
| W4-TC02 | `XLSX → PDF`                              | `real.xlsx`                                   | `735ff293-3114-469c-abce-cedb90b21527` |            `55` / `3745` / `41`            |          `6693`          | `COMPLETED` |
| W4-TC03 | `DOCX → PNG`                              | `real.docx`                                   | `1666abac-572e-42f3-996d-3788ebb49eb9` |            `57` / `3171` / `40`            |          `6672`          | `COMPLETED` |
| W4-TC04 | Tệp cận ngưỡng giới hạn (`≤ 20 MB`) | `real_15mb_pad.docx` (`15.03 MB`)           | `b1dc93a0-260a-4e0a-99f2-03b5eca02a19` |           `176` / `2034` / `43`           |          `3437`          | `COMPLETED` |
| W4-TC05 | Tệp đầu vào không hợp lệ / hỏng      | `sample.docx` (zip thiếu cấu trúc OpenXML) | `517410eb-9531-4c6b-a6e6-b8f7299edd88` |        N/A (worker bắt lỗi LibreOffice)        |             N/A             |  `FAILED`  |

## 3. Đối chiếu benchmark và giới hạn xử lý

- **Mốc tham chiếu Tuần 3 (`DOCX → PDF`, 3 nhóm kích thước):** `157/8494/91 ms`; `197/3078/40 ms`; `216/3348/41 ms`.
- **Nhận xét Tuần 4:**
  - `XLSX → PDF` (`convert: 3745 ms`) tốn thời gian chuyển đổi hơn `DOCX → PDF` (`2602 ms`) và `DOCX → PNG` (`3171 ms`).
  - Ở `W4-TC04` (`15.03 MB`), thời gian tải xuống từ S3 tăng lên `176 ms`, `convert` là `2034 ms`. Đây là tệp được độn dung lượng nên chủ yếu kiểm tra khả năng truyền tải, không đại diện cho tài liệu `15 MB` có nội dung thật.
  - `WallMs` phụ thuộc chu kỳ hỏi kết quả của script (khoảng 3 giây/lần) nên không dùng để so sánh tốc độ chuyển đổi giữa các trường hợp.
  - CloudWatch Logs trong phiên ghi nhận `Init Duration` `684.04 ms` và `Max Memory Used` `467 MB` trên giới hạn `2048 MB`.
  - Nhánh lỗi trả `status: FAILED` với thông báo `"LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported."`. Trạng thái này do Converter Worker ghi.
  - Luồng DLQ Handler đã được kiểm chứng ở Tuần 3 (`week3-dlq-002`). Trong phiên Tuần 4, các thông điệp lỗi còn nằm trong DLQ tại thời điểm quay video và được purge khi dọn dẹp.

## 4. Ảnh minh chứng liên quan

- [02-w4-e2e-completed.png](../evidence/02-w4-e2e-completed.png) — Kết quả kiểm thử đầu-cuối `W4-TC01` → `W4-TC04` trả `COMPLETED` kèm `timing_ms`.
- [03-cloudwatch-logs-failed-and-report.png](../evidence/03-cloudwatch-logs-failed-and-report.png) — CloudWatch Logs của lần thử `near_limit.docx` (`22990ab5-9ea3-49fc-9d7d-ebbb2d2e6c52`) bị `CONVERSION_FAILED`. Kết quả tệp cận ngưỡng đạt `COMPLETED` là của `real_15mb_pad.docx` (`W4-TC04`). `W4-TC05` có cùng thông báo lỗi nhưng không có ảnh riêng.