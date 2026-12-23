# 06 — Kế Hoạch Chuyển Tiếp Sang Tuần 4

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhóm:** Serverless (Thực hiện cá nhân)
- **Region:** `us-east-1` (N. Virginia)
- **Trạng thái:** `Chưa thực hiện`

---

## 1. Mục tiêu Tuần 4 (Phase 1 — Hoàn thiện và bàn giao)

- Kiểm thử tổng thể đầu-cuối cho cả `DOCX` và `XLSX` sang `PDF`, `PNG`, `JPG` với tệp dung lượng `≤ 20 MB`, cộng kịch bản tệp hỏng/rỗng rơi vào DLQ.
- Tổng hợp số liệu `timing.json` và đánh giá tối ưu chi phí (bộ nhớ Lambda `2048 MB`, `VisibilityTimeout = 1080s`, thời gian lưu log CloudWatch).
- Dọn dẹp toàn bộ đối tượng thử nghiệm, thông điệp tồn đọng và tài nguyên không còn dùng; ghi nhận chi phí cuối đợt trên AWS Learner Lab.
- Hoàn thiện báo cáo tổng kết, sơ đồ kiến trúc cuối cùng và quay video demo thời lượng `≤ 10` phút.

---

## 2. Hạng mục dự kiến triển khai (≥ 8 giờ/tuần)

| STT | Hạng mục | Nội dung chính | Sản phẩm đầu ra | Trạng thái |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Kiểm thử tổng thể | Chạy bộ test đủ định dạng (`DOCX`/`XLSX` → `PDF`/`PNG`/`JPG`, tệp `≤ 20 MB`, tệp hỏng/0 byte) qua API Gateway. | Bảng kết quả kiểm thử và ảnh chụp `week_4/evidence/` | `Chưa thực hiện` |
| 2 | Tối ưu chi phí & dọn dẹp | Xóa tệp test trên `doc-conversion-24110056`, purge SQS/DLQ, rà soát tài nguyên phát sinh phí và ghi tổng chi phí cuối đợt. | Bảng chi phí cuối đợt và biên bản dọn dẹp | `Chưa thực hiện` |
| 3 | Báo cáo & video demo | Viết báo cáo tổng kết (nêu trực tiếp tổng giờ, bảng khai báo AI, hash commit từng phần) và quay video demo `≤ 10` phút. | Báo cáo Tuần 4 và liên kết video demo | `Chưa thực hiện` |
| 4 | Rà soát tồn đọng Tuần 1–2 | Sửa liên kết ảnh `23-test-file-not-found.png` → `23-test-api-404-not-found.png`, dọn tệp tạm `app.py.bak` và `__pycache__/`. | Repository sạch, khớp toàn bộ đường dẫn | `Chưa thực hiện` |

---

## 3. Định hướng mở rộng chuyên đề lớn (sau Phase 1)

- **Chuyên đề lớn:** Automated office-document processing system (kế thừa mã nguồn và template IaC của Phase 1, giữ nguyên giới hạn `us-east-1`/`us-west-2`, `LabRole`, hạn mức EC2/EBS và ngân sách Learner Lab).
- **Phase 2:** Trích xuất nội dung văn bản và tích hợp Amazon Textract cho tài liệu dạng scan.
- **Phase 3:** Lưu trữ tài liệu, tìm kiếm và phân loại tự động.
- **Hướng nghiên cứu:** Tối ưu thời gian khởi động lạnh (cold-start optimization) cho Lambda Container Image dung lượng lớn (câu hỏi nghiên cứu, phương pháp thực nghiệm, đo đạc thực tế trên AWS và so sánh với các phương án thay thế).