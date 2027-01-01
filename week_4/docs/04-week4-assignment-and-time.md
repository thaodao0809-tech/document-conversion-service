# 04 — Phân bổ công việc, thời lượng và khai báo AI (Tuần 4)

- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Vai trò:** Thiết kế, triển khai AWS, kiểm thử tổng thể, tối ưu chi phí, viết báo cáo và quay video demo (thực hiện cá nhân).
- **Nhánh Git:** `main` (duy nhất, commit nối tiếp, không `amend`/`rebase`).
- **Tổng thời lượng Tuần 4:** `9.0` giờ (đạt yêu cầu tối thiểu `≥ 8.0` giờ/SV/tuần).
- **Bảng worklog chi tiết:** [worklog.csv](./worklog.csv)
- **Video demo (`≤ 10 phút`):** [Video demo (≤ 10 phút)](https://drive.google.com/file/d/1yfBlZtxJtL2-ylklvGLbzb2PwJJ-xxSm/view?usp=sharing)

## 1. Bảng hạng mục và mã commit trên nhánh `main`

| STT | Hạng mục thực hiện | Thời lượng | Trạng thái / Tài liệu & Mã commit |
| :---: | :--- | :---: | :--- |
| 1 | Đối soát 3 lưu ý Tuần 3 (`a143a63`, `d4772d7`, mốc `22–25/12/2026`, dọn 2 nhánh cục bộ đã merge vào `main`). | 1.0 giờ | Hoàn thành trong [week_3/docs/05-week3-assignment-and-time.md](../../week_3/docs/05-week3-assignment-and-time.md) (`ebd6d87`) |
| 2 | Kiểm thử tổng thể đầu-cuối (`W4-TC01` → `W4-TC05`, gồm `real_15mb_pad.docx` `15.03 MB` `COMPLETED` trong `3437 ms` và nhánh `FAILED`) và chụp minh chứng. | 2.5 giờ | Hoàn thành trong [01-end-to-end-and-limit-testing.md](./01-end-to-end-and-limit-testing.md) (`c438ffe`, ảnh: `35c8ff1`) |
| 3 | Tối ưu cấu hình, đối chiếu chi phí AWS Learner Lab (`$0.4 / $50.0`), dọn S3/SQS và tắt Event Source Mapping về `Disabled`. | 1.5 giờ | Hoàn thành trong [02-cost-optimization-and-cleanup.md](./02-cost-optimization-and-cleanup.md) (`c438ffe`, ảnh: `35c8ff1`) |
| 4 | Hoàn thiện bộ tài liệu Tuần 4 (`README.md`, `01`–`04`, `worklog.csv`), tổng kết Phase 1, lộ trình Phase 2–3 và đề cương nghiên cứu *cold-start*. | 2.5 giờ | Hoàn thành trong [week_4/README.md](../README.md) và [03-final-report-and-special-topic.md](./03-final-report-and-special-topic.md) (`8d12fc2`, `c438ffe`, `3aa5d8b`) |
| 5 | Quay, kiểm tra thời lượng (`≤ 10 phút`) và gắn liên kết video demo. | 1.5 giờ | Hoàn thành quay; gắn URL video ở đầu tệp (`c438ffe`) |

## 2. Khai báo sử dụng công cụ AI (Tuần 4)

| Ngày | Công cụ AI | Nội dung hỗ trợ | Phần sinh viên trực tiếp thực hiện |
| :--- | :--- | :--- | :--- |
| 31/12/2026 | ChatGPT / AI Assistant | Soạn cấu trúc Markdown cho bộ tài liệu `week_4`, lệnh PowerShell kiểm tra Git/AWS và kịch bản quay video demo. | Thực thi kiểm thử trên AWS Learner Lab, ghi nhận số đo và chi phí thực tế, chụp minh chứng và quay video demo. |
| 01/01/2027 | ChatGPT / AI Assistant | Rà soát, đồng bộ số liệu, chi phí `$0.4 / $50.0` và liên kết minh chứng giữa các tệp `week_4`. | Dọn tài nguyên sau phiên, kiểm tra liên kết trên GitHub, gắn URL video demo và quản lý commit nối tiếp trên `main`. |
| 01/01/2027 | Claude | Đối chiếu repository với yêu cầu đề bài; chạy thử mã nguồn với S3 giả lập; đề xuất nội dung sửa cho tài liệu Tuần 4, worklog và 3 dòng trong `week_3/infra/template.yaml`. | Kiểm tra lại nội dung, quyết định phần được áp dụng và commit lên `main`. |

## 3. Ảnh minh chứng liên quan

- [01-aws-resources-verified.png](../evidence/01-aws-resources-verified.png) — Xác nhận phiên AWS Learner Lab (`151055672046`, `us-east-1`) và 5 dịch vụ Phase 1.
- [02-w4-e2e-completed.png](../evidence/02-w4-e2e-completed.png) — Kết quả kiểm thử đầu-cuối `W4-TC01` → `W4-TC04` trả `COMPLETED`.
- [03-cloudwatch-logs-failed-and-report.png](../evidence/03-cloudwatch-logs-failed-and-report.png) — Log lần thử `near_limit.docx`: `CONVERSION_FAILED`, `RuntimeError` và dòng `REPORT` (`2048 MB`).
- [04-learner-lab-cost.png](../evidence/04-learner-lab-cost.png) — Chi phí lũy kế cuối đợt `Used $0.4 of $50` và `No running instance`.
- [05-post-cleanup-verified.png](../evidence/05-post-cleanup-verified.png) — Event Source Mapping ở trạng thái `Disabled` sau dọn dẹp.

**Cam kết:** Nội dung khai báo trên phản ánh trung thực phạm vi sử dụng công cụ AI trong Tuần 4. Sinh viên trực tiếp thực hiện và có thể giải thích toàn bộ cấu hình, mã nguồn và kết quả triển khai khi vấn đáp.