
# 05 — Phân Công, Tổng Hợp Thời Gian & Khai Báo Sử Dụng AI (Tuần 2)

**Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
**Chỉ tiêu kế hoạch Tuần 2:** Tối thiểu `8.0 giờ` thực tế.
**Tổng thời gian thực hiện thực tế Tuần 2:** **`10.5 giờ`** *(Đạt 131.25% kế hoạch)*.

## 1. Bảng tổng hợp phân bổ thời gian theo nhóm công việc

|       STT       | Nhóm nhiệm vụ                                                           |    Thời gian (giờ)    |     Tỷ trọng     | Minh chứng liên quan                                                |
| :-------------: | :------------------------------------------------------------------------- | :---------------------: | :----------------: | :-------------------------------------------------------------------- |
|        1        | Viết `Dockerfile`, cấu hình font tiếng Việt, build & push ECR       |         `2.5`         |     `23.8%`     | `worker/Dockerfile`, `docs/01-container-and-ecr.md`               |
|        2        | Triển khai Converter Worker Lambda & tối ưu xử lý LibreOffice/Poppler |         `2.5`         |     `23.8%`     | `worker/app.py`, `docs/02-lambda-worker-and-sqs.md`               |
|        3        | Cập nhật SQS (`VisibilityTimeout=1080s`), S3 Trigger & DLQ Handler     |         `2.0`         |     `19.0%`     | `dlq/dlq_handler.py`, `docs/02-lambda-worker-and-sqs.md`          |
|        4        | Phát triển API Handler Lambda & tích hợp API Gateway                   |         `2.0`         |     `19.0%`     | `api/handler.py`, `docs/03-api-gateway-and-endpoints.md`          |
|        5        | Kiểm thử end-to-end (thành công + lỗi/DLQ) & hoàn thiện tài liệu  |         `1.5`         |     `14.4%`     | `docs/04-testing-and-evidence.md`, `docs/worklog.csv`             |
| **Tổng** | **Toàn bộ hạng mục Tuần 2**                                     | **`10.5 giờ`** | **`100%`** | **Chi tiết từng phiên làm việc tại `docs/worklog.csv`** |

## 2. Khai báo công cụ AI đã sử dụng (AI Usage Declaration)

1. **Công cụ AI sử dụng:** ChatGPT / AI Coding Assistant.
2. **Mục đích và phạm vi hỗ trợ:**
   - Tra cứu danh sách thư viện hệ thống X11/Cairo/Mesa và gói font Unicode trên nền tảng Amazon Linux 2023 (`dnf`) để viết `worker/Dockerfile`.
   - Rà soát cách giải mã sự kiện SQS bọc thông báo S3/SNS (`extract_s3_records`) và cơ chế dọn dẹp thư mục tạm `/tmp/{file_id}` bằng `shutil.rmtree` trong `worker/app.py`.
   - Chuẩn hóa cấu trúc trình bày tài liệu báo cáo Markdown và bảng kiểm thử.
3. **Cam kết tự thực hiện và kiểm chứng:**
   - Sinh viên tự thiết kế kiến trúc luồng dữ liệu, tự lập trình các endpoint `POST /upload`, `GET /result/{file_id}`, tự triển khai và cấu hình toàn bộ tài nguyên trên AWS Console (`us-east-1`), trực tiếp chạy toàn bộ 8 kịch bản kiểm thử và chịu trách nhiệm hoàn toàn về mã nguồn cũng như kết quả báo cáo.
