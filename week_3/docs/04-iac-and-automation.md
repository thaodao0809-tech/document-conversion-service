# 04 — Chuẩn Hóa Hạ Tầng Bằng Mã (IaC) Và Tự Động Hóa Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)

---

## 1. Phạm vi template CloudFormation `week_3/infra/template.yaml`

Trong Tuần 3, template `week_3/infra/template.yaml` được xây dựng nhằm chuẩn hóa cấu hình hạ tầng của hệ thống dưới dạng Infrastructure as Code (IaC). Template mở rộng từ nền tảng đã mô tả tại `week_1/infra/foundation.yaml`, hướng đến việc mô tả các thành phần chính của kiến trúc Phase 1.

Template được sử dụng làm cơ sở tham khảo và hỗ trợ tái triển khai khi cần thiết. Trong phạm vi Tuần 3, nhóm **không thực hiện triển khai toàn bộ template thành CloudFormation Stack**, nhằm tránh tạo trùng hoặc ghi đè lên các tài nguyên AWS đã được cấu hình và vận hành trước đó.

| Nhóm tài nguyên | Logical ID trong template | Vai trò và cấu hình chính | Trạng thái thực tế |
| :--- | :--- | :--- | :--- |
| **Amazon S3** | `DocumentStorageBucket`, `DocumentBucketTlsPolicy` | Mô tả bucket lưu trữ tài liệu, bật 4 tùy chọn Block Public Access, mã hóa phía máy chủ bằng `AES256` và chính sách `DenyInsecureTransport` để từ chối yêu cầu không sử dụng HTTPS. | Bucket đã được tạo từ trước; bucket policy được áp dụng bằng script và kiểm tra bằng phản hồi `403 Forbidden` khi truy cập HTTP. |
| **Amazon SQS** | `ConversionDeadLetterQueue`, `ConversionMainQueue`, `MainQueueS3Policy` | Mô tả hàng đợi chính, Dead-Letter Queue (DLQ), thời gian Visibility Timeout `1080s` và `maxReceiveCount = 2`. | Main Queue và DLQ đã được cấu hình, vận hành và kiểm thử thực tế trong TC-05/TC-06. |
| **Amazon ECR** | `ConverterEcrRepository` | Mô tả repository `doc-converter-lambda`, cấu hình `ScanOnPush = false` và các tag nhận diện dự án. | Repository đã được tạo và sử dụng từ Tuần 1. |
| **AWS Lambda** | `ConverterWorkerFunction`, `DlqHandlerFunction`, `ApiHandlerFunction` | Mô tả ba Lambda Function tương ứng với xử lý chuyển đổi, xử lý DLQ và xử lý API. Tái sử dụng IAM Role `LabRole`; Worker có RAM `2048 MB`, Timeout `180s`, Ephemeral Storage `1024 MB` và biến môi trường `HOME=/tmp`. | Các Lambda Function đã được tạo và vận hành thực tế. |
| **API Gateway** | `DocumentHttpApi` | Mô tả HTTP API cung cấp hai route `POST /upload` và `GET /result/{file_id}`. | HTTP API và hai route đã được tạo, kiểm thử từ các tuần trước. |
| **CloudWatch Alarms** | `DlqVisibleMessagesAlarm`, `WorkerErrorsAlarm` | Mô tả cảnh báo khi số thông điệp đang chờ trong DLQ đạt từ `1` trở lên (`Period = 60s`) và khi Worker phát sinh lỗi (`Period = 300s`). | Hai CloudWatch Alarm đã được tạo và hiển thị trạng thái `OK` tại thời điểm chụp minh chứng. |

**Lưu ý về chính sách SQS:** Đối với quyền cho phép Amazon S3 gửi thông báo vào SQS, Service Principal cần khai báo là `s3.amazonaws.com`, kết hợp với các điều kiện `aws:SourceArn` và `aws:SourceAccount` để giới hạn nguồn gửi thông báo. Cần bảo đảm cấu hình `MainQueueS3Policy` trong template sử dụng đúng Service Principal trước khi dùng template để triển khai lại hạ tầng.

## 2. Kiểm tra template CloudFormation

Template được kiểm tra bằng lệnh AWS CLI:

```powershell
aws cloudformation validate-template `
  --region us-east-1 `
  --template-body file://week_3/infra/template.yaml
```

Kết quả trả về danh sách các tham số của template, bao gồm:

- `LabRoleArn`
- `ImageTag`
- `OwnerId`
- `ProjectName`

Lệnh thực thi thành công và không trả về lỗi validation. Kết quả này xác nhận template vượt qua bước kiểm tra của CloudFormation tại thời điểm thực hiện.

**Giới hạn kết quả:** Đây là bước kiểm tra template, không phải thao tác tạo hoặc cập nhật CloudFormation Stack. Các tài nguyên đang vận hành tiếp tục được quản lý theo cấu hình đã triển khai trước đó.

**Ảnh minh chứng:** [07-cloudformation-validate-template.png](../evidence/07-cloudformation-validate-template.png).

## 3. Tự động hóa bằng PowerShell

Script `week_3/scripts/run_week3_lab.ps1` được xây dựng để tự động hóa các thao tác cấu hình và kiểm tra cần thiết trong Tuần 3.

Script được chạy trong PowerShell với Execution Policy áp dụng cho phiên hiện tại:

```powershell
cd C:\Users\Shironase\Desktop\DTDM\document-conversion-service

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

.\week_3\scripts\run_week3_lab.ps1
```

Các công việc được script thực hiện:

1. **Kiểm tra CloudFormation:** Gọi `aws cloudformation validate-template` để kiểm tra template `week_3/infra/template.yaml`.
2. **Cấu hình bảo mật S3:** Áp dụng bucket policy `DenyInsecureTransport` cho bucket `doc-conversion-24110056`.
3. **Tạo hoặc cập nhật Dashboard:** Sử dụng cấu hình trong `week_3/monitoring/dashboard.json` để tạo hoặc cập nhật CloudWatch Dashboard `doc-conversion-week3-dashboard`.
4. **Tạo hoặc cập nhật cảnh báo:** Thiết lập hai CloudWatch Alarm:
   - `doc-conversion-dlq-messages-alarm`
   - `doc-converter-worker-errors-alarm`

Script hoàn thành các thao tác trên. Kết quả cập nhật Dashboard không ghi nhận lỗi validation (`DashboardValidationMessages: []`).

**Ảnh minh chứng:** 
- [01-cfn-validate-and-s3-tls.png](../evidence/01-cfn-validate-and-s3-tls.png)
- [02-cloudwatch-dashboard.png](../evidence/02-cloudwatch-dashboard.png)
- [03-cloudwatch-alarms.png](../evidence/03-cloudwatch-alarms.png)
- [10-week3-automation-script.png](../evidence/10-week3-automation-script.png)

## 4. Đánh giá kết quả

Qua quá trình thực hiện, Tuần 3 đã đạt được các kết quả chính:

- Chuẩn hóa cấu hình các thành phần hạ tầng quan trọng trong một template CloudFormation.
- Kiểm tra template bằng AWS CLI trước khi xem xét sử dụng cho việc tái triển khai.
- Tự động hóa các thao tác cấu hình S3, CloudWatch Dashboard và CloudWatch Alarms bằng PowerShell.
- Giảm thao tác cấu hình thủ công và giúp các bước thực hiện có thể được kiểm tra, lặp lại.
- Không triển khai đè toàn bộ CloudFormation Stack lên các tài nguyên đang vận hành trong AWS Academy Learner Lab.

Tuy nhiên, do giới hạn phạm vi thực hiện, kết quả Tuần 3 mới xác nhận việc kiểm tra template và tự động hóa một số cấu hình cụ thể. Chưa có kết quả kiểm thử triển khai toàn bộ kiến trúc bằng CloudFormation Stack.

## 5. Tài liệu và mã nguồn liên quan

| Nội dung | Đường dẫn |
| :--- | :--- |
| CloudFormation template Tuần 3 | [`week_3/infra/template.yaml`](../infra/template.yaml) |
| PowerShell automation script | [`week_3/scripts/run_week3_lab.ps1`](../scripts/run_week3_lab.ps1) |
| CloudWatch Dashboard configuration | [`week_3/monitoring/dashboard.json`](../monitoring/dashboard.json) |
| Tài liệu giám sát và cảnh báo | [`01-monitoring-and-alarms.md`](./01-monitoring-and-alarms.md) |
| Tài liệu bảo mật | [`02-security-hardening.md`](./02-security-hardening.md) |
| Tài liệu Retry, DLQ và Benchmark | [`03-retry-dlq-and-benchmark.md`](./03-retry-dlq-and-benchmark.md) |
| Tổng kết Tuần 3 | [`week_3/README.md`](../README.md) |

---

**Kết luận:** Việc chuẩn hóa hạ tầng bằng CloudFormation kết hợp với PowerShell giúp hệ thống có cấu hình được mô tả rõ ràng, hỗ trợ kiểm tra và tái triển khai trong các giai đoạn tiếp theo. Trong Tuần 3, template đã được kiểm tra hợp lệ và script tự động hóa đã được chạy thành công đối với các thao tác cấu hình được triển khai trong phạm vi bài thực hành.