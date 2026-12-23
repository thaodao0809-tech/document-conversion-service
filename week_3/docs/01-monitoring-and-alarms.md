# 01 — Giám Sát Tập Trung Và Cảnh Báo Với Amazon CloudWatch

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Region:** `us-east-1` (N. Virginia)

---

## 1. Cấu trúc CloudWatch Dashboard

- **Tên Dashboard:** `doc-conversion-week3-dashboard`
- **Tệp định nghĩa:** `week_3/monitoring/dashboard.json`
- **4 nhóm biểu đồ chính:**
  1. `Lambda Invocations & Errors`: theo dõi lượt gọi và lỗi của `doc-converter-worker`, `doc-dlq-handler`, `doc-api-handler`.
  2. `Lambda Duration (ms)`: theo dõi thời gian thực thi trung bình để phát hiện sớm nghẽn cổ chai LibreOffice.
  3. `SQS Main & DLQ Visible Messages`: theo dõi tin chờ (`Visible`), tin đang xử lý (`NotVisible`) trên `doc-conversion-queue-24110056` và tin lỗi trên `doc-conversion-dlq-24110056`.
  4. `API Gateway Requests & 4xx/5xx`: theo dõi lưu lượng và tỷ lệ lỗi trên `doc-conversion-api`.

---

## 2. Thiết lập CloudWatch Alarms

| Tên Alarm                            | Namespace / Metric                                   | Tài nguyên                    | Điều kiện kích hoạt                                                          | Trạng thái sau kiểm thử |
| :------------------------------------ | :--------------------------------------------------- | :------------------------------ | :-------------------------------------------------------------------------------- | :-------------------------- |
| `doc-conversion-dlq-messages-alarm` | `AWS/SQS` / `ApproximateNumberOfMessagesVisible` | `doc-conversion-dlq-24110056` | `Maximum >= 1` trong `1` chu kỳ `60s` (`TreatMissingData: notBreaching`) | `PENDING_LAB`             |
| `doc-converter-worker-errors-alarm` | `AWS/Lambda` / `Errors`                          | `doc-converter-worker`        | `Sum >= 1` trong `1` chu kỳ `300s` (`TreatMissingData: notBreaching`)    | `PENDING_LAB`             |

---

## 3. Lưu ý chi phí & vận hành trên Learner Lab

- Giữ số lượng widget gọn (`4` widget) và `2` alarm cơ bản để nằm trong hạn mức miễn phí / chi phí tối thiểu.
- Không bật SNS email tự động tránh phát sinh cấu hình thừa ngoài phạm vi Phase 1; kiểm tra trực tiếp trạng thái `OK` / `ALARM` trên Console và CLI.
- Sau khi hoàn tất chụp minh chứng, xóa tài nguyên thử nghiệm thừa và bấm `End Lab`.
