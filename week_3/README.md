# Tuần 3 — Tích hợp, Bảo mật, Giám sát (CloudWatch) và Tự động hóa IaC

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhóm:** Serverless (Thực hiện cá nhân)
- **Region:** `us-east-1` (N. Virginia)
- **Tổng thời lượng Tuần 3:** `6.0` giờ đã thực hiện trên máy (dự kiến cộng `2.5` giờ chạy Lab để đạt `8.5` giờ, vượt mức tối thiểu `≥ 8` giờ/tuần)

---

## 1. Hạng mục triển khai và mã commit

| STT | Hạng mục                                                                                   | Tệp chính                                                                                                                                                                                   | Trạng thái                                               | Hash commit      |
| :-: | :------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :--------------------------------------------------------- | :--------------- |
|  1  | Template CloudFormation toàn Phase 1 (TLS policy, SQS policy, 3 Lambda, HTTP API, 2 Alarms) | [`week_3/infra/template.yaml`](./infra/template.yaml "template.yaml")                                                                                                                           | Đã soạn trên máy (`Chưa thực hiện` validate CLI) | `Chưa điền` |
|  2  | Cấu hình CloudWatch Dashboard (4 widget) và đặc tả 2 Alarms                            | [`week_3/monitoring/dashboard.json`](./monitoring/dashboard.json "dashboard.json"), [`week_3/docs/01-monitoring-and-alarms.md`](./docs/01-monitoring-and-alarms.md "01-monitoring-and-alarms.md") | Đã soạn trên máy (`Chưa thực hiện` áp lên AWS) | `Chưa điền` |
|  3  | Rà soát và tăng cường bảo mật S3, SQS, Presigned URL                                 | [`week_3/docs/02-security-hardening.md`](./docs/02-security-hardening.md "02-security-hardening.md")                                                                                            | Đã soạn trên máy (`Chưa thực hiện` áp policy)   | `Chưa điền` |
|  4  | Kịch bản xác minh Retry → DLQ (TC-05/TC-06), đo `timing.json` và dọn dẹp           | [`week_3/docs/03-retry-dlq-and-benchmark.md`](./docs/03-retry-dlq-and-benchmark.md "03-retry-dlq-and-benchmark.md")                                                                             | Đã soạn trên máy (`Chưa thực hiện` kiểm thử)   | `Chưa điền` |
|  5  | Tài liệu IaC và script tự động chạy trong phiên Lab                                  | [`week_3/docs/04-iac-and-automation.md`](./docs/04-iac-and-automation.md "04-iac-and-automation.md"), [`week_3/scripts/run_week3_lab.ps1`](./scripts/run_week3_lab.ps1 "run_week3_lab.ps1")       | Đã soạn trên máy (`Chưa tiến hành` chạy Lab)    | `Chưa điền` |
|  6  | Phân công, thời lượng, mã commit và khai báo AI                                      | [`week_3/docs/05-week3-assignment-and-time.md`](./docs/05-week3-assignment-and-time.md "05-week3-assignment-and-time.md"), [`week_3/docs/worklog.csv`](./docs/worklog.csv "worklog.csv")          | Đã soạn trên máy                                      | `Chưa điền` |
|  7  | Kế hoạch chuyển tiếp sang Tuần 4 và định hướng chuyên đề lớn                   | [`week_3/docs/06-week4-plan.md`](./docs/06-week4-plan.md "06-week4-plan.md")                                                                                                                    | Đã soạn trên máy (`Chưa thực hiện`)              | `Chưa điền` |

---

## 2. Danh mục tài liệu và minh chứng

- [Template CloudFormation toàn Phase 1](./infra/template.yaml "template.yaml")
- [Cấu hình CloudWatch Dashboard](./monitoring/dashboard.json "dashboard.json")
- [Script tự động chạy trong phiên Lab](./scripts/run_week3_lab.ps1 "run_week3_lab.ps1")
- [01 — Giám sát tập trung và cảnh báo với Amazon CloudWatch](./docs/01-monitoring-and-alarms.md "01-monitoring-and-alarms.md")
- [02 — Rà soát và tăng cường bảo mật Tuần 3](./docs/02-security-hardening.md "02-security-hardening.md")
- [03 — Kịch bản xác minh Retry → DLQ, đo hiệu năng và dọn dẹp](./docs/03-retry-dlq-and-benchmark.md "03-retry-dlq-and-benchmark.md")
- [04 — Chuẩn hóa hạ tầng bằng mã (IaC) và tự động hóa](./docs/04-iac-and-automation.md "04-iac-and-automation.md")
- [05 — Phân công, thời lượng, mã commit và khai báo AI](./docs/05-week3-assignment-and-time.md "05-week3-assignment-and-time.md")
- [06 — Kế hoạch chuyển tiếp sang Tuần 4](./docs/06-week4-plan.md "06-week4-plan.md")
- [Worklog Tuần 3](./docs/worklog.csv "worklog.csv")
- Ảnh minh chứng AWS Learner Lab `evidence/` (`Chưa thực hiện`)

---

## 3. Khai báo sử dụng công cụ AI

- **Công cụ sử dụng:** ChatGPT.
- **Phần AI hỗ trợ:** Tra cứu và tham khảo cú pháp CloudFormation, cấu trúc JSON widget CloudWatch và lệnh AWS CLI; hỗ trợ rà soát kịch bản kiểm thử Retry → DLQ, bảo mật và cấu trúc tài liệu.
- **Phần sinh viên tự thực hiện:** Tổ chức thư mục `week_3/`, đối chiếu thông số tài nguyên thực tế (`151055672046`, `us-east-1`, `LabRole`), quản lý Git và chạy kiểm chứng trên AWS Learner Lab.