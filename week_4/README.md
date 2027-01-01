# Tuần 4 — Kiểm thử cuối kỳ, Chi phí, Dọn dẹp và Tổng kết

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhánh Git:** `main` (duy nhất, commit nối tiếp, không `amend`/`rebase`)
- **Môi trường AWS:** `us-east-1`, `LabRole`, gắn tag `Project` / `Owner`
- **Tổng thời lượng Tuần 4:** `9.0` giờ (đạt yêu cầu tối thiểu `≥ 8.0` giờ/SV/tuần)
- **Video demo (`≤ 10 phút`):** [Video demo (Google Drive)](https://drive.google.com/file/d/1yfBlZtxJtL2-ylklvGLbzb2PwJJ-xxSm/view?usp=sharing)

## 1. Cấu trúc tài liệu Tuần 4

| Tệp | Nội dung chính |
| :--- | :--- |
| [docs/01-end-to-end-and-limit-testing.md](./docs/01-end-to-end-and-limit-testing.md) | Kiểm thử đầu-cuối `DOCX`/`XLSX` (`≤ 20 MB`), tệp hỏng (`FAILED`) và thời gian xử lý theo định dạng. |
| [docs/02-cost-optimization-and-cleanup.md](./docs/02-cost-optimization-and-cleanup.md) | Tối ưu cấu hình, báo cáo chi phí AWS Learner Lab cuối đợt (`$0.4 / $50.0`) và checklist dọn tài nguyên. |
| [docs/03-final-report-and-special-topic.md](./docs/03-final-report-and-special-topic.md) | Báo cáo tổng kết Phase 1, đối soát 3 lưu ý Tuần 3, lộ trình Phase 2–3 và đề cương nghiên cứu *cold-start*. |
| [docs/04-week4-assignment-and-time.md](./docs/04-week4-assignment-and-time.md) | Phân bổ `9.0` giờ Tuần 4, bảng mã commit theo hạng mục trên `main` và khai báo AI theo ngày. |
| [docs/worklog.csv](./docs/worklog.csv) | Bảng worklog chi tiết `9.0` giờ của Tuần 4. |

## 2. Danh mục ảnh minh chứng Tuần 4

| STT | Tệp ảnh | Nội dung xác minh |
| :---: | :--- | :--- |
| 01 | [01-aws-resources-verified.png](./evidence/01-aws-resources-verified.png) | Phiên AWS Learner Lab (`151055672046`, `us-east-1`, timestamp) và danh sách 5 dịch vụ đang chạy. |
| 02 | [02-w4-e2e-completed.png](./evidence/02-w4-e2e-completed.png) | Kết quả kiểm thử đầu-cuối `W4-TC01` → `W4-TC04` trả `COMPLETED` kèm `timing_ms` (gồm tệp `15.03 MB`). |
| 03 | [03-cloudwatch-logs-failed-and-report.png](./evidence/03-cloudwatch-logs-failed-and-report.png) | CloudWatch Logs của lần thử `near_limit.docx`: `CONVERSION_FAILED`, `RuntimeError` và dòng `REPORT` (`2048 MB`). |
| 04 | [04-learner-lab-cost.png](./evidence/04-learner-lab-cost.png) | Trang AWS Learner Lab ghi nhận tổng chi phí cuối đợt `Used $0.4 of $50` và `No running instance`. |
| 05 | [05-post-cleanup-verified.png](./evidence/05-post-cleanup-verified.png) | Event Source Mapping ở trạng thái `Disabled` sau dọn dẹp (rõ Account ID, region, thời gian). |

## 3. Khai báo sử dụng AI (Tuần 4)

| Ngày | Công cụ | Phạm vi hỗ trợ | Phần sinh viên trực tiếp thực hiện |
| :--- | :--- | :--- | :--- |
| 31/12/2026 | ChatGPT / AI Assistant | Dựng cấu trúc Markdown cho `week_4`, lệnh PowerShell đối soát Git/AWS và kịch bản quay video demo. | Thực thi kiểm thử trên AWS Learner Lab, ghi nhận log và chi phí thực tế, chụp minh chứng và quay video demo. |
| 01/01/2027 | ChatGPT / AI Assistant | Rà soát, đồng bộ số liệu, chi phí `$0.4 / $50.0` và liên kết minh chứng giữa các tệp `week_4`. | Dọn tài nguyên sau phiên, kiểm tra liên kết trên GitHub, gắn URL video demo và quản lý commit nối tiếp trên `main`. |
| 01/01/2027 | Claude | Đối chiếu repository với yêu cầu đề bài; chạy thử mã nguồn với S3 giả lập; đề xuất nội dung sửa cho tài liệu Tuần 4, worklog và 3 dòng trong `week_3/infra/template.yaml`. | Kiểm tra lại nội dung, quyết định phần được áp dụng và commit lên `main`. |