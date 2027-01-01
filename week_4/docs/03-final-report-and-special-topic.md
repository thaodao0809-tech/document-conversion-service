# 03 — Báo cáo tổng kết Phase 1 và lộ trình chuyên đề lớn

## 1. Tổng kết Phase 1 (4 tuần)

- **Kiến trúc triển khai:** `API Gateway → API Handler Lambda → S3 Presigned PUT (input/) → SQS (+ DLQ) → Converter Worker Lambda (Container 2048 MB, timeout 180s, LibreOffice, Poppler, font Unicode) → S3 (output/) → GET /result/{file_id}`.
- **Tuân thủ AWS Learner Lab:** Triển khai tại region `us-east-1` (`Account: 151055672046`), sử dụng execution role `LabRole` (không tạo IAM user/role mới), gắn tag `Project` / `Owner`, ép kết nối HTTPS/TLS trên S3 (`403` với HTTP), chi phí lũy kế cuối đợt `$0.4 / $50.0`.
- **Giám sát CloudWatch:** Dashboard `doc-conversion-week3-dashboard` (4 widget) và 2 Alarms. Ở Tuần 3 cả 2 ở `OK`; tại thời điểm quay video Tuần 4, `doc-converter-worker-errors-alarm` ở `OK`, còn `doc-conversion-dlq-messages-alarm` ở `In alarm` do có thông điệp lỗi trong DLQ.
- **Tái sử dụng hạ tầng:** Template CloudFormation [week_3/infra/template.yaml](../../week_3/infra/template.yaml) và mã nguồn Phase 1 là nền tảng cho các giai đoạn tiếp theo. Ngày `01/01/2027` đã sửa 3 dòng trong template (service principal của S3 và hai `ImageUri`); template chưa được triển khai thành CloudFormation Stack.

## 2. Đối soát 3 lưu ý từ nhận xét Tuần 3

1. **Mã commit:** Bảng commit và worklog Tuần 3 dùng `a143a63` và `d4772d7`. Hai hash cũ `b843371`, `d01e694` có cùng nội dung và đã xuất hiện lại trên `main` sau merge `b6c6bce` (`27/12/2026`) khôi phục lịch sử commit.
2. **Ảnh minh chứng Tuần 3:** Xác nhận thư mục `week_3/evidence/` và [week_3/README.md](../../week_3/README.md) khớp đủ `11` tệp ảnh (`01` đến `11`).
3. **Mốc thời gian:** Đã điều chỉnh [week_3/docs/05-week3-assignment-and-time.md](../../week_3/docs/05-week3-assignment-and-time.md) khớp lịch Git `22–25/12/2026`.

## 3. Lộ trình chuyên đề lớn: Automated office-document processing system

- **Phase 2 (Content extraction + Textract cho bản scan):** Tái sử dụng pipeline S3, SQS và template IaC của Phase 1; phân nhánh tài liệu có sẵn lớp văn bản (trích xuất trực tiếp) và tài liệu PDF/ảnh scan (gọi bất đồng bộ Amazon Textract trong giới hạn region `us-east-1`/`us-west-2`, `LabRole` và ngân sách của AWS Learner Lab).
- **Phase 3 (Document storage, search, and classification):** Chuẩn hóa metadata cùng nội dung đã trích xuất từ Phase 2, tổ chức lưu trữ có cấu trúc, lập chỉ mục tìm kiếm và gắn nhãn phân loại tài liệu tự động.

## 4. Hướng nghiên cứu: Cold-start optimization for large images

- **Câu hỏi nghiên cứu:** Với AWS Lambda Container Image kích thước lớn đóng gói LibreOffice và font Unicode, phương pháp tối ưu nào giảm `Init Duration` và độ trễ phân vị `p95` rõ rệt nhất mà vẫn giữ chi phí thấp trong giới hạn AWS Learner Lab?
- **Phương pháp thực nghiệm:** Thực hiện các đợt gọi ép cold start lặp lại (cập nhật biến môi trường giữa mỗi lần đo) trên cùng bộ tệp `DOCX`/`XLSX` (`≤ 20 MB`) tại `us-east-1`, tách riêng `Init Duration` khỏi thời gian chuyển đổi tài liệu.
- **Chỉ số đo trên AWS (kèm mốc cơ sở Phase 1):** `Init Duration (ms)` (mốc Phase 1: `655.08–684.04 ms`), `Duration (ms)` (warm: `1986.20–2012.95 ms`), `Billed Duration (ms)`, `Max Memory Used (MB)` (`467 MB` cold / `505 MB` warm trên `2048 MB`) từ CloudWatch Logs và dung lượng container image trên Amazon ECR (`664.17 MB`).
- **So sánh các hướng tiếp cận:**
  1. **Cấu hình cơ sở:** Image `doc-converter-lambda` (`664.17 MB`) cài LibreOffice, Poppler và bộ font Unicode ở mức `2048 MB`.
  2. **Tối giản layer container:** Loại bỏ gói ngôn ngữ/tài liệu không dùng, chỉ giữ thành phần LibreOffice Writer/Calc, Poppler và bộ font Unicode tiếng Việt cần thiết.
  3. **Tách image theo tác vụ và tinh chỉnh bộ nhớ:** Tách luồng `DOCX/XLSX → PDF` khỏi bước chuyển PDF sang ảnh, đồng thời so sánh mức RAM `2048 MB` với mức cao hơn theo tỷ lệ rút ngắn thời gian chạy trên chi phí `GB-s`.

## 5. Ảnh minh chứng liên quan

- [01-aws-resources-verified.png](../evidence/01-aws-resources-verified.png) — Xác nhận phiên AWS Learner Lab (`151055672046`, `us-east-1`) và 5 dịch vụ Phase 1.
- [02-w4-e2e-completed.png](../evidence/02-w4-e2e-completed.png) — Kết quả kiểm thử tổng thể `W4-TC01` → `W4-TC04` trả `COMPLETED`.
- [03-cloudwatch-logs-failed-and-report.png](../evidence/03-cloudwatch-logs-failed-and-report.png) — Log lần thử `near_limit.docx`: `CONVERSION_FAILED`, `RuntimeError` và dòng `REPORT` (`2048 MB`).
- [04-learner-lab-cost.png](../evidence/04-learner-lab-cost.png) — Chi phí lũy kế cuối đợt `Used $0.4 of $50` và `No running instance`.
- [05-post-cleanup-verified.png](../evidence/05-post-cleanup-verified.png) — Event Source Mapping ở trạng thái `Disabled` sau dọn dẹp.