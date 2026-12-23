# 04 — Chuẩn Hóa Hạ Tầng Bằng Mã (IaC) Và Tự Động Hóa Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Region:** `us-east-1` (N. Virginia)
- **Trạng thái xác minh trên AWS:** `Chưa thực hiện` (sẽ cập nhật sau phiên chạy AWS Learner Lab)

---

## 1. Phạm vi template `week_3/infra/template.yaml`

Template CloudFormation mở rộng từ `week_1/infra/foundation.yaml` để mô tả đầy đủ kiến trúc Phase 1 (dùng làm cơ sở tái triển khai, **không deploy đè** lên tài nguyên đang chạy):

| Nhóm tài nguyên | Logical ID trong template | Vai trò và ràng buộc Learner Lab | Trạng thái trên AWS |
| :--- | :--- | :--- | :--- |
| **Amazon S3** | `DocumentStorageBucket`, `DocumentBucketTlsPolicy` | Bucket `doc-conversion-24110056`, bật đủ 4 cờ chặn public access, mã hóa `AES256`, chính sách `DenyInsecureTransport` từ chối yêu cầu có `aws:SecureTransport = false`. | `Chưa thực hiện` (áp policy) |
| **Amazon SQS** | `ConversionDeadLetterQueue`, `ConversionMainQueue`, `MainQueueS3Policy` | DLQ `doc-conversion-dlq-24110056` và Main Queue `doc-conversion-queue-24110056` (`VisibilityTimeout = 1080s`, `maxReceiveCount = 2`), giới hạn `sqs:SendMessage` cho `s3.amazonaws.com` theo `aws:SourceArn` và `aws:SourceAccount`. | `Chưa thực hiện` (đối chiếu policy) |
| **Amazon ECR** | `ConverterEcrRepository` | Repository `doc-converter-lambda` (`ScanOnPush = false`), gắn đủ 2 tag `Project` và `Owner`. | Đã tạo từ Tuần 1 |
| **AWS Lambda** | `ConverterWorkerFunction`, `DlqHandlerFunction`, `ApiHandlerFunction` | Dùng lại `arn:aws:iam::151055672046:role/LabRole` (không tạo IAM Role mới); worker cấp `2048 MB` RAM, Timeout `180s`, Ephemeral storage `1024 MB`, `HOME=/tmp`. | Đã dựng từ Tuần 2 |
| **API Gateway** | `DocumentHttpApi` | HTTP API `doc-conversion-api` phục vụ 2 route `POST /upload` và `GET /result/{file_id}`. | Đã dựng từ Tuần 2 |
| **CloudWatch Alarms** | `DlqVisibleMessagesAlarm`, `WorkerErrorsAlarm` | Cảnh báo khi DLQ có `>= 1` thông điệp (`Period = 60s`) và khi `doc-converter-worker` có `>= 1` lỗi (`Period = 300s`). | `Chưa thực hiện` |

---

## 2. Tự động hóa bằng `week_3/scripts/run_week3_lab.ps1`

Script PowerShell gom 4 thao tác lặp lại để chạy gọn trong 1 phiên Learner Lab:

1. Kiểm tra cú pháp `week_3/infra/template.yaml` bằng `aws cloudformation validate-template`.
2. Áp dụng bucket policy `DenyInsecureTransport` lên `doc-conversion-24110056`.
3. Tạo hoặc cập nhật CloudWatch Dashboard `doc-conversion-week3-dashboard` từ `week_3/monitoring/dashboard.json`.
4. Tạo hoặc cập nhật 2 CloudWatch Alarms (`doc-conversion-dlq-messages-alarm`, `doc-converter-worker-errors-alarm`).

- **Kết quả chạy thực tế:** `Chưa tiến hành`.
- **Ảnh minh chứng dự kiến lưu tại:** `week_3/evidence/` (`Chưa thực hiện`).

---

## 3. Ranh giới an toàn khi tái triển khai

- Không chạy `aws cloudformation create-stack` trùng tên tài nguyên đang tồn tại (`doc-conversion-24110056`, `doc-conversion-queue-24110056`, `doc-conversion-dlq-24110056`, `doc-converter-lambda`) để tránh lỗi *AlreadyExists*.
- Khi cần dựng môi trường mới hoàn toàn (ví dụ Phase 2), truyền giá trị `OwnerId` khác qua tham số `Parameters`.