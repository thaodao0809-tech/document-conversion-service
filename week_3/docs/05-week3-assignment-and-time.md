# 05 — Phân Công, Thời Lượng, Mã Commit Và Khai Báo Công Cụ AI Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)
- **Tổng thời lượng Tuần 3:** `9.0` giờ
- **Yêu cầu thời lượng:** Tối thiểu `8.0` giờ/tuần

## 1. Phân bổ hạng mục và thời lượng thực hiện

Các hạng mục công việc chuyên môn chính của Tuần 3 được thực hiện trải từ `22/12/2026` đến `25/12/2026` (triển khai và benchmark chính ngày `22–23/12/2026`, commit ảnh minh chứng ngày `24/12/2026`, hoàn thiện tài liệu ngày `25/12/2026`), với tổng thời lượng `9.0` giờ, đáp ứng yêu cầu tối thiểu của học phần. Sau phiên thực hiện chính, trong các ngày `24–25/12/2026`, sinh viên tiếp tục rà soát, chỉnh sửa tài liệu, bổ sung ảnh minh chứng và hoàn thiện repository GitHub. Ngày commit phản ánh thời điểm cập nhật mã nguồn và tài liệu lên repository, không nhất thiết trùng với ngày thực hiện công việc.

| STT | Hạng mục thực hiện | Thời lượng | Kết quả |
| :---: | :--- | :---: | :--- |
| 1 | Xây dựng template CloudFormation mô tả hạ tầng Phase 1 (`week_3/infra/template.yaml`). | 2.0 giờ | Hoàn thành template và kiểm tra bằng AWS CLI `validate-template`. Commit: `a143a63`. |
| 2 | Cấu hình CloudWatch Dashboard gồm 4 widget và 2 CloudWatch Alarms (`week_3/monitoring/dashboard.json`, `week_3/docs/01-monitoring-and-alarms.md`). | 1.5 giờ | Dashboard và hai Alarms đã được tạo trên AWS. Commit: `d4772d7`. |
| 3 | Hoàn thiện tài liệu bảo mật, kịch bản kiểm thử Retry/DLQ và kế hoạch thực hiện Tuần 4 (`02`, `03`, `06`). | 1.5 giờ | Hoàn thành các tài liệu tương ứng trong thư mục `week_3/docs/`. |
| 4 | Xây dựng script tự động hóa `week_3/scripts/run_week3_lab.ps1` và tài liệu IaC `04`. | 1.0 giờ | Script đã chạy thực tế, thực hiện kiểm tra template, cấu hình S3 và cập nhật CloudWatch. Commit: `0c58160`. |
| 5 | Thực hiện phiên kiểm chứng trên AWS Learner Lab: kiểm tra TLS `403`, Dashboard/Alarms, Retry/DLQ qua TC-05/TC-06 với `week3-dlq-002`, đo `timing.json` cho 3 nhóm kích thước và thu thập ảnh minh chứng, dọn dẹp tài nguyên thử nghiệm. | 3.0 giờ | Hoàn thành các kịch bản kiểm thử, thu thập kết quả đo và ảnh minh chứng; khôi phục cấu hình hàng đợi và dọn dữ liệu thử nghiệm. |
| | **Tổng cộng** | **9.0 giờ** | **Đạt yêu cầu thời lượng Tuần 3.** |

### Kết quả đo hiệu năng được thực hiện

Ba nhóm tệp DOCX được sử dụng trong quá trình đo:

| Nhóm thử nghiệm | Kích thước tệp | Số mẫu |
| :--- | :---: | :---: |
| Small | `0.18 MB` | 1 |
| Mid | `~2.0 MB` | 1 |
| Large | `7.81 MB` | 1 |

Kết quả chi tiết về thời gian tải xuống, chuyển đổi, tải kết quả lên S3 và tổng thời gian xử lý được trình bày trong tài liệu [03 — Retry, DLQ và Benchmark](./03-retry-dlq-and-benchmark.md).

**Lưu ý:** Mỗi nhóm kích thước chỉ có một mẫu thử nghiệm. Các số liệu được sử dụng để quan sát ban đầu, không đại diện cho kết quả benchmark thống kê có độ tin cậy cao.

## 2. Mã commit liên quan

Các mã commit dưới đây được sử dụng để đối chiếu những hạng mục đã thực hiện trong Tuần 3:

| Mã commit | Nội dung |
| :--- | :--- |
| `a143a63` | Template CloudFormation Phase 1. |
| `d4772d7` | CloudWatch Dashboard và cấu hình Alarms. |
| `0c58160` | Script tự động hóa và tài liệu IaC. |

Các mã commit được ghi ở dạng rút gọn để thuận tiện đối chiếu với lịch sử Git của repository.

## 3. Khai báo sử dụng công cụ AI

### 3.1. Công cụ đã sử dụng

- **Tên công cụ:** ChatGPT.
- **Phiên bản / model:** GPT-6.

### 3.2. Phạm vi AI hỗ trợ

ChatGPT được sử dụng như công cụ hỗ trợ tham khảo và rà soát trong quá trình thực hiện, cụ thể:

- Tham khảo cú pháp và cách tổ chức tài nguyên trong AWS CloudFormation.
- Hỗ trợ rà soát cấu trúc JSON của CloudWatch Dashboard và các cấu hình CloudWatch Alarm.
- Tham khảo cách sử dụng AWS CLI và PowerShell để kiểm tra, cấu hình tài nguyên AWS.
- Hỗ trợ rà soát kịch bản kiểm thử Retry/DLQ, cách trình bày kết quả benchmark và nội dung tài liệu kỹ thuật.
- Hỗ trợ kiểm tra tính nhất quán giữa các tài liệu Markdown trong thư mục `week_3/`.

### 3.3. Phần sinh viên trực tiếp thực hiện

Sinh viên trực tiếp thực hiện và chịu trách nhiệm đối với các công việc sau:

- Tổ chức thư mục và quản lý mã nguồn trong repository GitHub.
- Đối chiếu cấu hình và trạng thái tài nguyên thực tế trên AWS Academy Learner Lab.
- Thực hiện cấu hình, kiểm tra SQS Event Source Mapping và xử lý vấn đề liên quan đến image digest của `doc-dlq-handler`.
- Chạy các kịch bản kiểm thử thực tế TC-05/TC-06 và kiểm tra log trên CloudWatch.
- Tạo các tệp thử nghiệm, thực hiện đo thời gian xử lý và đối chiếu dữ liệu `timing.json`.
- Chụp, lưu trữ ảnh minh chứng, quản lý commit và kiểm tra kết quả trên repository.

**Cam kết:** Nội dung khai báo trên phản ánh phạm vi sử dụng AI trong quá trình thực hiện Tuần 3. Các thao tác cấu hình, kiểm thử trên AWS Learner Lab, thu thập kết quả thực tế và quản lý repository do sinh viên trực tiếp thực hiện.
> **Ghi chú đối soát lịch sử Git:** Hai mã commit cũ `b843371` và `d01e694` đã thay đổi do chỉnh sửa lịch sử commit cục bộ trước khi nộp; hai commit tương ứng đang tồn tại trên nhánh `main` là `a143a63` và `d4772d7`.
