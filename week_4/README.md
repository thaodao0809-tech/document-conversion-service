# Tuần 4 — Kiểm thử cuối kỳ, Chi phí, Dọn dẹp và Tổng kết

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhánh Git:** `main` (duy nhất, commit nối tiếp, không `amend`/`rebase`)
- **Môi trường AWS:** `us-east-1`, `LabRole`, gắn tag `Project` / `Owner`
- **Tổng thời lượng Tuần 4:** `9.0` giờ (đạt yêu cầu tối thiểu `≥ 8.0` giờ/SV/tuần)
- **Video demo (`≤ 10 phút`):** [Video demo (Google Drive)](https://drive.google.com/file/d/1yfBlZtxJtL2-ylklvGLbzb2PwJJ-xxSm/view?usp=sharing)

## 1. Cấu trúc tài liệu Tuần 4

| Tệp                                                                                        | Nội dung chính                                                                                                                           |
| :------------------------------------------------------------------------------------------ | :----------------------------------------------------------------------------------------------------------------------------------------- |
| [`docs/01-end-to-end-and-limit-testing.md`](./docs/01-end-to-end-and-limit-testing.md)     | Kiểm thử đầu-cuối `DOCX`/`XLSX` (`≤ 20 MB`), tệp hỏng (`Retry → DLQ → FAILED`) và thời gian xử lý theo định dạng. |
| [`docs/02-cost-optimization-and-cleanup.md`](./docs/02-cost-optimization-and-cleanup.md)   | Tối ưu cấu hình, báo cáo chi phí AWS Learner Lab cuối đợt và checklist dọn tài nguyên.                                       |
| [`docs/03-final-report-and-special-topic.md`](./docs/03-final-report-and-special-topic.md) | Báo cáo tổng kết Phase 1, đối soát 3 lưu ý Tuần 3, lộ trình Phase 2–3 và đề cương nghiên cứu *cold-start*.           |
| [`docs/04-week4-assignment-and-time.md`](./docs/04-week4-assignment-and-time.md)           | Phân bổ `9.0` giờ Tuần 4, bảng mã commit trên `main` và khai báo AI theo ngày.                                               |

## 2. Danh mục ảnh minh chứng Tuần 4

> Cập nhật bảng này khớp đúng số tệp thực tế trong `./evidence/` trước khi push cuối kỳ (đảm bảo 0 liên kết 404; mỗi ảnh Console/CLI hiển thị rõ **Account ID, Region và thời gian**).

| STT | Tệp ảnh                                                                | Nội dung xác minh                                                                                        |
| :-: | :----------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------- |
| 01 | [01-aws-resources-verified.png](./evidence/01-aws-resources-verified.png) | Phiên AWS Learner Lab (`Account ID`, `us-east-1`, timestamp) và danh sách tài nguyên đang chạy. |

## 3. Khai báo sử dụng AI (Tuần 4)

| Ngày      | Công cụ              | Phạm vi hỗ trợ                                                                                           | Phần sinh viên trực tiếp thực hiện                                                                                                             |
| :--------- | :--------------------- | :---------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------------------------------------------------------------------------------------------------- |
| 31/12/2026 | ChatGPT / AI Assistant | Dựng cấu trúc Markdown cho `week_4`, lệnh PowerShell đối soát Git/AWS và dàn ý quay video demo. | Thực thi kiểm thử trên AWS Learner Lab, ghi nhận log và chi phí thực tế, chụp minh chứng, quay video và quản lý commit trên `main`. |
