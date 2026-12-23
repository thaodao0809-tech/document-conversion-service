# 03 — Kịch Bản Xác Minh Retry → DLQ, Đo Hiệu Năng Và Dọn Dẹp Tài Nguyên Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Region:** `us-east-1` (N. Virginia)
- **Trạng thái thực thi trên AWS:** `Chưa thực hiện` (sẽ cập nhật sau phiên chạy AWS Learner Lab)

---

## 1. Kịch bản xác minh TC-05 / TC-06 (Retry → DLQ → DLQ Handler)

| Mã ca | Kịch bản kiểm thử | Kết quả mong đợi | Trạng thái / Kết quả thực tế |
| :--- | :--- | :--- | :--- |
| **TC-05** | Tải tệp `.docx` hỏng cấu trúc lên `input/pdf/<file_id>/corrupt.docx` | `doc-converter-worker` ném ngoại lệ; `doc-conversion-queue-24110056` (`VisibilityTimeout = 1080s`) giao lại đủ `maxReceiveCount = 2` lần rồi chuyển thông điệp sang `doc-conversion-dlq-24110056`. | `Chưa thực hiện` |
| **TC-06** | Theo dõi `doc-conversion-dlq-24110056`, trigger `doc-dlq-handler` và gọi `GET /result/{file_id}` | `doc-dlq-handler` ghi `status: "FAILED"` vào `output/<file_id>/status.json`; API trả đúng `FAILED`; CloudWatch Alarm `doc-conversion-dlq-messages-alarm` chuyển sang `ALARM` khi có `>= 1` thông điệp. | `Chưa thực hiện` |

### Các bước dự kiến thực hiện khi mở Lab
1. Tạo tệp `.docx` không hợp lệ và đẩy lên S3 theo tiền tố `input/pdf/<file_id>/corrupt.docx`.
2. Theo dõi log CloudWatch của `doc-converter-worker` để xác nhận đủ 2 lần nhận thông điệp thất bại.
3. Kiểm tra `doc-conversion-dlq-24110056`, log CloudWatch của `doc-dlq-handler` và tệp `output/<file_id>/status.json`.
4. Gọi `GET /result/{file_id}` qua API Gateway để đối chiếu phản hồi `FAILED`.

---

## 2. Khung đo hiệu năng (`timing.json`) theo 3 nhóm dung lượng

| Nhóm dung lượng | Định dạng đầu vào → đầu ra | Số mẫu | `download` (ms) | `convert` (ms) | `upload` (ms) | Tổng (ms) | Trạng thái |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| Nhóm 1 (`< 1 MB`) | `DOCX / XLSX → PDF, PNG` | — | — | — | — | — | `Chưa thực hiện` |
| Nhóm 2 (`1–5 MB`) | `DOCX / XLSX → PDF, PNG` | — | — | — | — | — | `Chưa thực hiện` |
| Nhóm 3 (`5–20 MB`) | `DOCX / XLSX → PDF, PNG` | — | — | — | — | — | `Chưa thực hiện` |

---

## 3. Danh mục kiểm tra và dọn dẹp tài nguyên sau phiên Lab

| STT | Nhóm tài nguyên | Thao tác dự kiến sau khi chốt minh chứng | Trạng thái |
| :---: | :--- | :--- | :--- |
| 1 | Đối tượng thử nghiệm trong `doc-conversion-24110056` (`input/`, `output/`) | Xóa các tệp mẫu tạm sau khi đã lưu kết quả đo và ảnh chụp. | `Chưa tiến hành` |
| 2 | Thông điệp tồn đọng trong `doc-conversion-queue-24110056` và `doc-conversion-dlq-24110056` | Purge thông điệp test lỗi sau khi xác minh xong Alarm `ALARM` → `OK`. | `Chưa tiến hành` |
| 3 | Dashboard và Alarm thử nghiệm trên CloudWatch | Rà soát giữ lại cấu hình cần cho báo cáo Tuần 3–4, tránh tạo thêm tài nguyên ngoài phạm vi. | `Chưa tiến hành` |
| 4 | Phiên AWS Academy Learner Lab | Bấm `End Lab` ngay sau khi hoàn tất phiên kiểm thử để bảo vệ ngân sách `$50`. | `Chưa tiến hành` |