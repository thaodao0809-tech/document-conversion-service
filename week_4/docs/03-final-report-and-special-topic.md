# 03 — Báo cáo tổng kết Phase 1 và lộ trình chuyên đề lớn

## 1. Tổng kết Phase 1 (4 tuần)

- **Kiến trúc triển khai:** `API Gateway → API Handler Lambda → S3 Presigned PUT (input/) → SQS (+ DLQ) → Converter Worker Lambda (Container ≥ 2048 MB, timeout 180s, LibreOffice, Poppler, font Unicode) → S3 (output/) → GET /result/{file_id}`.
- **Tuân thủ AWS Learner Lab:** Triển khai tại region `us-east-1`, sử dụng execution role `LabRole` (không tạo IAM user/role mới), gắn tag `Project` / `Owner`, giám sát bằng CloudWatch Dashboard (4 widget) và 2 Alarms (`OK`), ép kết nối HTTPS/TLS trên S3 (`403` với HTTP).
- **Tái sử dụng hạ tầng:** Template CloudFormation (`week_3/infra/template.yaml`) và mã nguồn Phase 1 là nền tảng trực tiếp cho các giai đoạn mở rộng tiếp theo.

## 2. Đối soát 3 lưu ý từ nhận xét Tuần 3

1. **Mã commit:** Đã cập nhật `b843371` → `a143a63` và `d01e694` → `d4772d7` trong `week_3/docs/05-week3-assignment-and-time.md`, kèm ghi chú rõ việc chỉnh sửa lịch sử commit cục bộ trước khi nộp.
2. **Ảnh minh chứng Tuần 3:** Xác nhận `week_3/evidence/` và `week_3/README.md` khớp đủ `11` tệp ảnh (`01` đến `11`).
3. **Mốc thời gian:** Đã điều chỉnh `week_3/docs/05-week3-assignment-and-time.md` khớp lịch Git `22–25/12/2026`.

## 3. Lộ trình chuyên đề lớn: Automated office-document processing system

- **Phase 2 (Content extraction + Textract cho bản scan):** Tái sử dụng pipeline S3, SQS và template IaC của Phase 1; phân nhánh tài liệu có sẵn lớp văn bản (trích xuất trực tiếp) và tài liệu PDF/ảnh scan (gọi bất đồng bộ Amazon Textract trong giới hạn region `us-east-1`/`us-west-2`, `LabRole` và ngân sách của AWS Learner Lab).
- **Phase 3 (Document storage, search, and classification):** Chuẩn hóa metadata cùng nội dung đã trích xuất từ Phase 2, tổ chức lưu trữ có cấu trúc, lập chỉ mục tìm kiếm và gắn nhãn phân loại tài liệu tự động.

## 4. Hướng nghiên cứu: Cold-start optimization for large images

- **Câu hỏi nghiên cứu:** Với AWS Lambda Container Image kích thước lớn đóng gói LibreOffice và font Unicode, phương pháp tối ưu nào giảm `Init Duration` và độ trễ phân vị `p95` rõ rệt nhất mà vẫn giữ chi phí thấp trong giới hạn AWS Learner Lab?
- **Phương pháp thực nghiệm:** Thực hiện các đợt gọi ép cold start lặp lại (cập nhật biến môi trường giữa mỗi lần đo) trên cùng bộ tệp `DOCX`/`XLSX` (`≤ 20 MB`) tại `us-east-1`, tách riêng `Init Duration` khỏi thời gian chuyển đổi tài liệu.
- **Chỉ số đo trên AWS:** `Init Duration (ms)`, `Duration (ms)`, `Billed Duration (ms)`, `Max Memory Used (MB)` từ CloudWatch Logs và dung lượng container image trên Amazon ECR (`MB`).
- **So sánh các hướng tiếp cận:**
  1. **Cấu hình cơ sở:** Image cài đầy đủ bộ LibreOffice và gói font mở rộng ở mức `2048 MB`.
  2. **Tối giản layer container:** Loại bỏ gói ngôn ngữ/tài liệu không dùng, chỉ giữ thành phần LibreOffice Writer/Calc, Poppler và bộ font Unicode tiếng Việt cần thiết.
  3. **Tách image theo tác vụ và tinh chỉnh bộ nhớ:** Tách luồng `DOCX/XLSX → PDF` khỏi bước chuyển PDF sang ảnh, đồng thời so sánh mức RAM `2048 MB` với mức cao hơn theo tỷ lệ rút ngắn thời gian chạy trên chi phí `GB-s`.