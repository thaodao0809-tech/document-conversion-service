# 01 — Kiểm thử tổng thể và đánh giá giới hạn (`≤ 20 MB`)

## 1. Mục tiêu và điều kiện biên

- Xác minh toàn bộ luồng đầu-cuối: `API Gateway (POST /upload) → Lambda Presigned PUT (300s) → S3 (input/) → SQS (visibility 1080s, maxReceive 2, DLQ) → Converter Worker Lambda (Container ≥ 2048 MB, timeout 180s, LibreOffice) → S3 (output/) → GET /result/{file_id}`.
- Xác nhận ràng buộc dung lượng tệp đầu vào theo yêu cầu đề bài: `≤ 20 MB`.
- Xác nhận hiển thị tiếng Việt Unicode (font cài trong container image) và xử lý tệp hỏng đi đúng nhánh `Retry → DLQ → FAILED`.

## 2. Bảng kết quả kiểm thử tổng thể

| Mã TC | Kịch bản | Tệp đầu vào | Đầu ra kỳ vọng | Thời gian đo (`ms`) | Trạng thái |
| :--- | :--- | :--- | :--- | :---: | :---: |
| W4-TC01 | `DOCX → PDF` (có dấu tiếng Việt) | `sample.docx` (`[CHÈN_KB_MB]`) | `COMPLETED`, PDF đúng bố cục và font Unicode | `[CHÈN_MS]` | `[ĐẠT/CHƯA]` |
| W4-TC02 | `XLSX → PDF` | `sample.xlsx` (`[CHÈN_KB_MB]`) | `COMPLETED`, bảng tính xuất đầy đủ | `[CHÈN_MS]` | `[ĐẠT/CHƯA]` |
| W4-TC03 | `DOCX → PNG/JPG` | `sample.docx` (`[CHÈN_KB_MB]`) | `COMPLETED`, ảnh xuất rõ nét | `[CHÈN_MS]` | `[ĐẠT/CHƯA]` |
| W4-TC04 | Tệp cận ngưỡng giới hạn (`≤ 20 MB`) | `near_limit.docx` (`[CHÈN_MB] ≤ 20 MB`) | Hoàn tất trong timeout `180s`, không lỗi bộ nhớ | `[CHÈN_MS]` | `[ĐẠT/CHƯA]` |
| W4-TC05 | Tệp hỏng (`corrupt.docx`) | `corrupt.docx` | Retry đủ `maxReceiveCount = 2` → DLQ → `FAILED` | `[CHÈN_MS]` | `[ĐẠT/CHƯA]` |

## 3. Đối chiếu benchmark và giới hạn xử lý

- **Mốc tham chiếu Tuần 3 (3 nhóm kích thước `DOCX → PDF`):** `157/8494/91 ms`; `197/3078/40 ms`; `216/3348/41 ms`.
- **Nhận xét Tuần 4:** `[CẬP_NHẬT_SAU_KHI_ĐIỀN_SỐ_ĐO_THỰC_TẾ]` — so sánh độ trễ lần gọi đầu (cold start) với các lần gọi tiếp theo (warm start) và mức chênh lệch giữa `DOCX` với `XLSX`.