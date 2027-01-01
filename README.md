# Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Giảng viên hướng dẫn:** ThS. Huỳnh Xuân Phụng
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhóm:** Serverless (Thực hiện cá nhân)
- **Repository:** [thaodao0809-tech/document-conversion-service](https://github.com/thaodao0809-tech/document-conversion-service)

---

## 1. Tổng quan dự án

Hệ thống chuyển đổi định dạng tài liệu văn phòng (`DOCX`, `XLSX` dung lượng ≤ 20 MB) sang `PDF` hoặc hình ảnh (`PNG`/`JPG`) theo kiến trúc Serverless trên AWS.

Lõi xử lý sử dụng **Headless LibreOffice** được đóng gói dưới dạng **AWS Lambda Container Image**, kết hợp **Amazon S3** để lưu trữ dữ liệu, **Amazon SQS** để xử lý bất đồng bộ và cơ chế **Dead-Letter Queue (DLQ)** để tiếp nhận các thông điệp không được xử lý thành công sau số lần nhận được cấu hình.

Hệ thống cung cấp API upload và truy xuất kết quả thông qua Amazon API Gateway. Client sử dụng S3 Presigned URL để tải tệp trực tiếp lên S3 và tải kết quả sau khi xử lý hoàn tất.

---

## 2. Cấu trúc lưu trữ theo tuần

| Thư mục | Nội dung chính | Trạng thái |
|---|---|:---:|
| [`week_1/`](./week_1/) | Nghiên cứu dịch vụ AWS, thiết kế kiến trúc, sơ đồ luồng dữ liệu, thiết lập hạ tầng nền tảng (`us-east-1`, `LabRole`, S3, SQS, ECR), gắn tag, worklog và minh chứng Tuần 1. | Hoàn thành |
| [`week_2/`](./week_2/) | Xây dựng Docker Image tích hợp LibreOffice, font tiếng Việt và công cụ chuyển PDF thành ảnh; đẩy Image lên ECR; triển khai Converter Worker, API Handler, tích hợp S3 → SQS và API Gateway; kiểm thử luồng DOCX → PDF. | Hoàn thành |
| [`week_3/`](./week_3/) | Thiết lập CloudWatch Dashboard và Alarms; kiểm tra bảo mật S3; kiểm thử cơ chế Retry/DLQ; benchmark thời gian chuyển đổi DOCX → PDF với ba mức dung lượng; xây dựng CloudFormation template và PowerShell script hỗ trợ tự động hóa. | Hoàn thành |
| [`week_4/`](./week_4/) | Kiểm thử tổng thể đầu-cuối (`DOCX`/`XLSX` ≤ 20 MB, `DOCX` → `PNG`, tệp cận ngưỡng `15.03 MB` và tệp lỗi `FAILED`), đối chiếu chi phí AWS Learner Lab (`$0.4 / $50.0`), dọn dẹp tài nguyên, hoàn thiện báo cáo tổng kết Phase 1, lộ trình Phase 2–3, đề cương nghiên cứu *cold-start* và video demo. | Hoàn thành |

---

## 3. Nhật ký tiến độ đã xác minh

- **Tuần 1 — Hoàn thành:** Nghiên cứu các dịch vụ AWS cần thiết (Lambda Container Image, ECR, S3, SQS, API Gateway) và các giới hạn của AWS Learner Lab. Thiết kế kiến trúc xử lý bất đồng bộ sử dụng S3 Presigned URL, SQS và DLQ; xây dựng sơ đồ hệ thống; khởi tạo hạ tầng nền tảng tại region `us-east-1` bằng execution role `LabRole` có sẵn và gắn tag `Project`/`Owner`.  
  *(Chi tiết xem tại thư mục [`week_1/`](./week_1/)).*

- **Tuần 2 — Hoàn thành:** Xây dựng và push Lambda Container Image tích hợp LibreOffice, Poppler và font Unicode lên ECR; triển khai Converter Worker Lambda; cấu hình S3 Event Notification, SQS và DLQ; triển khai API Handler Lambda và API Gateway với hai endpoint `POST /upload` và `GET /result/{file_id}`. Đã kiểm thử đầu-cuối thành công luồng DOCX → PDF thông qua API Gateway và xác nhận kết quả `COMPLETED`. Chức năng xử lý DLQ đã được cấu hình nhưng chưa kiểm thử đầu-cuối bằng thông điệp lỗi thực tế.  
  *(Chi tiết xem tại thư mục [`week_2/`](./week_2/)).*

- **Tuần 3 — Hoàn thành:** Thiết lập CloudWatch Dashboard để theo dõi hoạt động của hệ thống và cấu hình hai CloudWatch Alarms; kiểm tra bảo mật kết nối HTTPS/TLS đối với S3; thực hiện kiểm thử cơ chế Retry và Dead-Letter Queue (DLQ) thông qua tình huống tài liệu lỗi, xác nhận thông điệp được chuyển đến DLQ, DLQ Handler ghi nhận xử lý và trạng thái `FAILED` được cập nhật, truy xuất thông qua API. Bên cạnh đó, thực hiện benchmark chuyển đổi DOCX → PDF với ba mức dung lượng tệp; xây dựng CloudFormation template và PowerShell script hỗ trợ kiểm tra, tự động hóa một số thao tác triển khai.  
  *(Chi tiết xem tại thư mục [`week_3/`](./week_3/).)*

- **Tuần 4 — Hoàn thành:** Hoàn tất kiểm thử tổng thể đầu-cuối (`W4-TC01` → `W4-TC05`, gồm `DOCX → PDF`, `XLSX → PDF`, `DOCX → PNG`, tệp cận ngưỡng `15.03 MB` đạt `COMPLETED` trong `3437 ms` và nhánh báo lỗi `FAILED`); đối chiếu chi phí lũy kế AWS Learner Lab (`$0.4 / $50.0`); dọn tệp tạm S3, purge hàng đợi SQS/DLQ và tắt Event Source Mapping về `Disabled`; hoàn thiện báo cáo tổng kết Phase 1, lộ trình Phase 2–3, đề cương nghiên cứu *cold-start* và gắn [video demo (Google Drive)](https://drive.google.com/file/d/1yfBlZtxJtL2-ylklvGLbzb2PwJJ-xxSm/view?usp=sharing).  
  *(Chi tiết xem tại thư mục [`week_4/`](./week_4/).)*

---

## 4. Quy tắc bảo mật và minh bạch AI

### 4.1. Bảo mật thông tin

- Không lưu trữ `Access Key`, `Secret Key`, `Session Token`, Presigned URL còn hiệu lực hoặc thông tin xác thực nhạy cảm trong repository.
- Không công khai các thông tin có thể cấp quyền truy cập vào tài nguyên AWS.
- Các tệp kiểm thử và kết quả được lưu trữ theo cấu trúc S3 đã thiết kế; không bật quyền truy cập công khai cho bucket nếu không có yêu cầu cụ thể.

### 4.2. Minh bạch sử dụng AI

- **Công cụ AI sử dụng:** ChatGPT; Claude (tuần 4: rà soát repository, soạn nội dung sửa tài liệu, hướng dẫn triển khai/dọn dẹp và bản nháp báo cáo cuối kỳ).
- **Phạm vi hỗ trợ:** Tra cứu và tham khảo cách cài đặt thư viện hệ thống, font Unicode trên Amazon Linux 2023; hỗ trợ rà soát lỗi trong Dockerfile và mã nguồn xử lý; hỗ trợ kiểm tra tính nhất quán của kiến trúc, câu chữ và định dạng tài liệu.
- **Phần sinh viên trực tiếp thực hiện:** Thiết kế và điều chỉnh kiến trúc; triển khai, cấu hình tài nguyên trên AWS Learner Lab; build và push Container Image; viết và chỉnh sửa mã nguồn; thực hiện kiểm thử thực tế và đối chiếu kết quả trên AWS.

---

## 5. Triển khai và dọn dẹp

### 5.1. Triển khai

Yêu cầu: AWS Learner Lab đang chạy ở `us-east-1`, có AWS CLI, Docker và PowerShell.

1. Tạo S3, SQS Main Queue, DLQ và ECR theo [tài liệu tuần 1](./week_1/docs/03-foundation_setup.md). Đặt Visibility Timeout `1080` giây, `maxReceiveCount = 2`.
2. Build và push container image theo [tài liệu container và ECR](./week_2/docs/01-container-and-ecr.md).
3. Tạo 3 Lambda dùng `LabRole` và các trigger theo [tài liệu Worker và SQS](./week_2/docs/02-lambda-worker-and-sqs.md).
4. Tạo HTTP API theo [tài liệu API Gateway](./week_2/docs/03-api-gateway-and-endpoints.md).
5. Áp dụng policy HTTPS, tạo Dashboard và Alarms:

```powershell
.\week_3\scripts\run_week3_lab.ps1
```

### 5.2. Dọn dẹp

1. Chuyển trigger của `doc-converter-worker` và `doc-dlq-handler` về `Disabled`.
2. Xóa tệp kiểm thử:

```powershell
aws s3 rm s3://doc-conversion-24110056/input/ --recursive
aws s3 rm s3://doc-conversion-24110056/output/ --recursive
```

3. Purge hai hàng đợi SQS trên Console, sau đó bấm **End Lab**.

### 5.3. Chi phí cuối đợt

Cost Explorer (09/12/2026 – 01/01/2027, trước credit) ghi nhận tổng `$0.42`: CloudWatch `$0.34`, ECR `$0.08`, các dịch vụ còn lại `$0.00`.

Sinh viên chịu trách nhiệm đối với các quyết định thiết kế, cấu hình, mã nguồn và kết quả triển khai; đồng thời có khả năng giải thích các nội dung đã thực hiện khi được yêu cầu.
