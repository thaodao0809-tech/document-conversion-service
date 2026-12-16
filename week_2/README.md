# Tuần 2 — Đóng gói Container Worker, luồng S3 → SQS → Lambda và API Gateway

Tuần 2 hoàn thành việc đóng gói Headless LibreOffice vào container image, triển khai các hàm Lambda xử lý chuyển đổi bất đồng bộ, mở API giao tiếp qua Amazon API Gateway và kiểm thử toàn luồng trên AWS Learner Lab (`us-east-1`).

## Kết quả trên AWS

Trong khung thời gian tuần 2, đã triển khai và kiểm thử end-to-end các thành phần tính toán và giao tiếp trên nền hạ tầng của tuần 1 (`doc-conversion-24110056`, `doc-conversion-queue-24110056`, `doc-conversion-dlq-24110056`, `doc-converter-lambda`):

- **Container Image & ECR:** Xây dựng [`worker/Dockerfile`](./worker/Dockerfile) từ base image `public.ecr.aws/lambda/python:3.12-x86_64`, cài đặt trực tiếp gói RPM **LibreOffice `24.8.4.2`**, `poppler-utils` (`pdftoppm`), thư viện đồ họa X11/Cairo/Mesa và bộ font Unicode/tiếng Việt (`Noto`, `DejaVu`), push lên `151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda`.
- **Converter Worker Lambda (`doc-converter-worker-24110056`):** Chạy từ container image với `LabRole`, RAM `2048 MB`, Timeout `180s`, Ephemeral Storage `1024 MB`, `HOME=/tmp` và `TMPDIR=/tmp`. Xử lý chuyển đổi `DOCX/XLSX → PDF, PNG, JPG`, đo chi tiết thời gian (`download`, `convert`, `upload`) vào `timing.json`, cập nhật `status.json` (`COMPLETED`) và tự động dọn dẹp `/tmp/{file_id}` sau mỗi lần chạy.
- **SQS Main Queue & S3 Event Notification:** Cập nhật **Visibility Timeout từ `300s` lên `1080s`** (`6 × 180s` Lambda timeout — khắc phục đúng giới hạn đã ghi nhận ở tuần 1), giữ `maxReceiveCount = 2`, bổ sung SQS Access Policy khóa `aws:SourceArn` và `aws:SourceAccount`, gắn S3 Event Notification với prefix `input/` và Event Source Mapping `BatchSize = 1`.
- **DLQ Handler Lambda (`doc-dlq-handler-24110056`):** Lắng nghe `doc-conversion-dlq-24110056` (`BatchSize = 1`), tự động ghi đè `output/{file_id}/status.json` với `status = FAILED` kèm nguyên nhân lỗi khi tác vụ vượt quá số lần retry.
- **API Handler Lambda & API Gateway (`doc-conversion-api-24110056`):** Mở 2 endpoint `POST /upload` (kiểm tra định dạng `.docx`/`.xlsx`, tạo `file_id`, khởi tạo `status.json = PROCESSING` và cấp Presigned PUT URL hết hạn `300s`) và `GET /result/{file_id}` (trả trạng thái xử lý, `timing_ms` và danh sách Presigned GET URL hết hạn `300s`).

Tuần 2 **chưa triển khai** CloudWatch Dashboard/Alarms, tự động hóa IaC toàn diện hay dọn dẹp tài nguyên cuối kỳ. Các hạng mục này được chuyển sang tuần 3. Xem [nguồn dữ liệu và giao thức hệ thống](../docs/data-sources.md).

## Sơ đồ kiến trúc tuần 2

![Kiến trúc luồng xử lý tuần 2](./diagrams/architecture_week2.drawio.png)

## Tài liệu và minh chứng

- [Kế hoạch tuần 2](./docs/00-plan.md)
- [Đóng gói Container Image và Amazon ECR](./docs/01-container-and-ecr.md)
- [Cấu hình Converter Worker Lambda, SQS và DLQ](./docs/02-lambda-worker-and-sqs.md)
- [Đặc tả API Gateway và API Handler Lambda](./docs/03-api-gateway-and-endpoints.md)
- [Kịch bản kiểm thử và danh mục minh chứng](./docs/04-testing-and-evidence.md)
- [Phân công, mốc thời gian và khai báo AI](./docs/05-week2-assignment-and-time.md)
- [Kế hoạch tuần 3 — tài liệu riêng](./docs/06-week3-plan.md)
- [Mã nguồn API Handler `api/handler.py`](./api/handler.py)
- [Mã nguồn Converter Worker `worker/app.py`](./worker/app.py)
- [Mã nguồn DLQ Handler `dlq/dlq_handler.py`](./dlq/dlq_handler.py)
- [Cấu hình đóng gói `worker/Dockerfile`](./worker/Dockerfile)
- [Sơ đồ kiến trúc `diagrams/week2-architecture.png`](./diagrams/week2-architecture.png)
- [Ảnh minh chứng triển khai và kiểm thử `evidence/`](./evidence/)
- [Worklog tuần 2](./docs/worklog.csv)

## Phân công và thời lượng tuần 2

- **Người thực hiện:** Đào Nguyên Phương Thảo — MSSV `24110056`.
- **Tổng thời lượng thực hiện tuần 2:** **`10.5 giờ`** (đạt mức tối thiểu `≥ 8 giờ/tuần`, chi tiết từng phiên làm việc xem tại [`docs/worklog.csv`](./docs/worklog.csv) và [`docs/05-week2-assignment-and-time.md`](./docs/05-week2-assignment-and-time.md)):
  - Đóng gói `Dockerfile` (`python:3.12-x86_64` + LibreOffice `24.8.4.2` RPM + font tiếng Việt) và push ECR: **`2.5 giờ`**.
  - Triển khai Converter Worker Lambda (`2048 MB`, `180s`, `HOME=/tmp`) và đo `timing.json`: **`2.5 giờ`**.
  - Cấu hình SQS (`VisibilityTimeout = 1080s`), S3 Event Notification (`input/`) và DLQ Handler Lambda: **`2.0 giờ`**.
  - Phát triển API Handler Lambda (`POST /upload`, `GET /result/{file_id}`) và tích hợp API Gateway: **`2.0 giờ`**.
  - Kiểm thử end-to-end (DOCX/XLSX sang PDF/PNG/JPG, file nhiều trang, file hỏng/mật khẩu) và hoàn thiện báo cáo: **`1.5 giờ`**.

## Khai báo sử dụng công cụ AI

- **Công cụ sử dụng:** ChatGPT / AI Coding Assistant.
- **Phần AI hỗ trợ:** Tra cứu danh sách thư viện hệ thống X11/Cairo/Mesa và gói font Unicode trên nền tảng Amazon Linux 2023 (`dnf`) để viết `worker/Dockerfile`; rà soát xử lý ngoại lệ giải mã bản tin S3/SNS trong `worker/app.py` và chuẩn hóa cấu trúc tài liệu Markdown.
- **Phần sinh viên tự thực hiện:** Tự thiết kế luồng trạng thái `PROCESSING → COMPLETED / FAILED`, tự viết mã nguồn xử lý nghiệp vụ (`api/handler.py`, `worker/app.py`, `dlq/dlq_handler.py`), trực tiếp cấu hình toàn bộ dịch vụ trên AWS Console (`us-east-1`), thực hiện kiểm thử và đối chiếu log thực tế.

## Kế hoạch tuần 3

Mở tài liệu [Kế hoạch tuần 3](./docs/06-week3-plan.md). Trọng tâm tuần 3 gồm: dựng CloudWatch Dashboard và Alarms giám sát hàng đợi/DLQ, hoàn thiện template IaC (CloudFormation/SAM), đo benchmark hiệu năng theo kích thước tệp và thực hiện cleanup tài nguyên cuối kỳ.
