# 05 — Phân Công, Thời Lượng, Mã Commit Và Khai Báo Công Cụ AI Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhóm:** Serverless (Thực hiện cá nhân)
- **Region:** `us-east-1` (N. Virginia)
- **Tổng thời lượng dự kiến / đã ghi nhận:** `6.0` giờ soạn thảo & chuẩn bị trên máy (sẽ cộng thêm `2.5` giờ chạy Lab và kiểm thử để đạt `8.5` giờ, vượt mức tối thiểu `≥ 8` giờ/tuần)

---

## 1. Bảng hạng mục, thời lượng và mã commit

| STT | Ngày | Hạng mục công việc | Tệp / Minh chứng chính | Số giờ | Trạng thái | Hash commit |
| :---: | :---: | :--- | :--- | :---: | :--- | :--- |
| 1 | `23/12/2026` | Soạn template CloudFormation toàn Phase 1 (TLS policy, SQS policy, 3 Lambda, HTTP API, 2 Alarms) | `week_3/infra/template.yaml` | `2.0` | Đã soạn trên máy (`Chưa thực hiện` validate CLI) | `Chưa điền` |
| 2 | `23/12/2026` | Thiết kế cấu hình CloudWatch Dashboard (4 widget) và đặc tả 2 Alarms | `week_3/monitoring/dashboard.json`, `week_3/docs/01-monitoring-and-alarms.md` | `1.5` | Đã soạn trên máy (`Chưa thực hiện` áp lên AWS) | `Chưa điền` |
| 3 | `23/12/2026` | Lập tài liệu bảo mật, kịch bản xác minh Retry → DLQ (TC-05/TC-06) và khung đo `timing.json` | `week_3/docs/02-security-hardening.md`, `week_3/docs/03-retry-dlq-and-benchmark.md` | `1.5` | Đã soạn trên máy (`Chưa thực hiện` kiểm thử) | `Chưa điền` |
| 4 | `23/12/2026` | Viết tài liệu IaC và script tự động chạy trong phiên Lab | `week_3/docs/04-iac-and-automation.md`, `week_3/scripts/run_week3_lab.ps1` | `1.0` | Đã soạn trên máy (`Chưa tiến hành` chạy Lab) | `Chưa điền` |
| 5 | `Chưa thực hiện` | Mở Learner Lab, chạy script, xác minh TC-05/TC-06, đo `timing.json`, chụp ảnh và `End Lab` | `week_3/evidence/` | `2.5` (dự kiến) | `Chưa thực hiện` | `Chưa điền` |

---

## 2. Khai báo sử dụng công cụ AI (đưa trực tiếp lên báo cáo website)

| Ngày | Công cụ AI | Phạm vi hỗ trợ | Phần sinh viên tự thực hiện và kiểm chứng |
| :--- | :--- | :--- | :--- |
| `23/12/2026` | ChatGPT / Gemini | Tham khảo cú pháp CloudFormation, cấu trúc JSON widget CloudWatch, script PowerShell AWS CLI và rà soát câu chữ tài liệu | Tổ chức thư mục `week_3/`, sửa chuỗi service principal, đối chiếu thông số tài nguyên thực tế (`151055672046`, `us-east-1`, `LabRole`), quản lý Git và chạy kiểm chứng trên AWS Learner Lab |