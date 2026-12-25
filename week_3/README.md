# Tuần 3 — Giám sát hệ thống, kiểm thử Retry/DLQ, tăng cường bảo mật và tự động hóa triển khai

Tuần 3 tập trung hoàn thiện khả năng giám sát và vận hành Document Format Conversion Service trên AWS Lambda. Các công việc chính bao gồm xây dựng CloudWatch Dashboard và Alarms, kiểm thử cơ chế Retry và Dead Letter Queue (DLQ), tăng cường bảo mật S3, xây dựng CloudFormation template, tự động hóa các thao tác cấu hình AWS và đo lường thời gian xử lý tài liệu.

Tuần 3 tiếp tục sử dụng các tài nguyên đã triển khai trong hai tuần trước trên AWS Academy Learner Lab, Region `us-east-1`. Các thay đổi được thực hiện theo hướng củng cố hệ thống hiện có, không thay thế kiến trúc xử lý tài liệu S3 → SQS → Lambda đã hoàn thiện trong Tuần 2.

---

## Kết quả triển khai trên AWS

### 1. Xây dựng CloudWatch Dashboard và Alarms

Tạo CloudWatch Dashboard `doc-conversion-week3-dashboard` để theo dõi hoạt động của hệ thống.

Các nhóm chỉ số được cấu hình:

- Lambda: số lần gọi, lỗi và thời gian thực thi.
- SQS: số lượng thông điệp đang chờ xử lý.
- DLQ: số lượng thông điệp lỗi được chuyển vào hàng đợi.
- API Gateway: số lượng request và các chỉ số phản hồi HTTP.

Tạo hai CloudWatch Alarms:

| Alarm | Tài nguyên giám sát | Mục đích |
|---|---|---|
| `doc-conversion-dlq-messages-alarm` | SQS DLQ | Phát hiện thông điệp lỗi xuất hiện trong DLQ. |
| `doc-converter-worker-errors-alarm` | Lambda Worker | Theo dõi lỗi phát sinh trong quá trình xử lý tài liệu. |

Tại thời điểm ghi nhận evidence, cả hai Alarms đều ở trạng thái `OK`.

Dashboard được điều chỉnh dimension API Gateway theo `ApiId` của HTTP API `doc-conversion-api` để phù hợp với loại API đang sử dụng.

### 2. Tăng cường bảo mật S3

Rà soát và bổ sung các thiết lập bảo mật cho S3 Bucket `doc-conversion-24110056`.

Các nội dung thực hiện:

- Duy trì Block Public Access để hạn chế truy cập công khai.
- Sử dụng mã hóa mặc định phía máy chủ SSE-S3.
- Bổ sung Bucket Policy với điều kiện `aws:SecureTransport` nhằm từ chối các yêu cầu truyền dữ liệu không sử dụng HTTPS.
- Kiểm tra hành vi truy cập HTTP và xác nhận yêu cầu không bảo mật bị từ chối.

Các thiết lập này giúp tăng cường bảo vệ dữ liệu đầu vào và đầu ra trong quá trình xử lý tài liệu.

### 3. Kiểm thử Retry và Dead Letter Queue

Tiếp tục kiểm tra cơ chế xử lý lỗi đã được cấu hình từ Tuần 2.

Các thành phần tham gia:

- SQS Main Queue: `doc-conversion-queue-24110056`.
- SQS Dead Letter Queue: `doc-conversion-dlq-24110056`.
- Lambda Worker: `doc-converter-worker`.
- Lambda DLQ Handler: `doc-dlq-handler`.

Trong quá trình kiểm thử, sử dụng file đầu vào rỗng để tạo lỗi xử lý tại Worker.

Thông tin ghi nhận:

| Thuộc tính | Giá trị |
|---|---|
| File ID | `week3-dlq-002` |
| Lỗi | `Empty file (0 bytes).` |
| Sự kiện Worker | `CONVERSION_FAILED` |
| Số lần thử được ghi nhận | 2 lần |
| DLQ Handler | Ghi nhận `DLQ_MESSAGE_PROCESSED` |

CloudWatch Logs ghi nhận Worker phát sinh lỗi trong các lần xử lý. Sau đó, DLQ Handler tiếp nhận thông điệp và ghi nhận sự kiện `DLQ_MESSAGE_PROCESSED`.

**Giới hạn kiểm thử:** Kết quả trên xác nhận các lần xử lý lỗi tại Worker và hoạt động xử lý thông điệp được ghi nhận tại DLQ Handler. Không sử dụng riêng kết quả này để kết luận mọi trường hợp Retry/DLQ đều hoạt động thành công trong mọi tình huống.

### 4. Kiểm thử API với tài liệu bị lỗi

Sử dụng file `corrupt-real.docx` để kiểm tra khả năng phát hiện lỗi chuyển đổi và phản ánh trạng thái thất bại qua API.

Thông tin lần kiểm thử:

| Thuộc tính | Giá trị |
|---|---|
| Tên file | `corrupt-real.docx` |
| File ID | `e76758e6-35b1-4669-ac22-04bc3b752c69` |
| Định dạng đầu ra | `pdf` |
| S3 input key | `input/pdf/e76758e6-35b1-4669-ac22-04bc3b752c69/corrupt-real.docx` |

Kết quả ghi nhận:

- Worker tiếp nhận file đầu vào và bắt đầu xử lý.
- LibreOffice không tạo được file PDF đầu ra.
- Worker ghi nhận lỗi chuyển đổi.
- Trạng thái xử lý được cập nhật thành `FAILED` trong `status.json`.
- API `GET /result/{file_id}` trả về trạng thái `FAILED` cùng thông tin lỗi.

Thông báo lỗi:

`LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported.`

Kết quả này xác nhận API có thể phản ánh trạng thái thất bại của một tác vụ chuyển đổi tài liệu bị lỗi.

**Lưu ý:** Đây là một lần kiểm thử lỗi chuyển đổi của Worker và API, không phải bằng chứng cho lần kiểm thử DLQ với `week3-dlq-002`. Hai trường hợp được ghi nhận riêng biệt.

### 5. Đo lường thời gian xử lý theo ba nhóm kích thước

Thực hiện đo thời gian xử lý tài liệu theo ba nhóm kích thước nhằm quan sát sự thay đổi về hiệu năng khi kích thước file đầu vào tăng.

Các công đoạn được theo dõi:

- `download`: tải file đầu vào từ S3.
- `convert`: thực hiện chuyển đổi bằng LibreOffice.
- `upload`: tải kết quả lên S3.

Kết quả thời gian được lưu trong `timing.json` của từng tác vụ.

Việc phân tích tập trung vào thời gian của từng công đoạn và tổng thời gian xử lý, qua đó hỗ trợ đánh giá ảnh hưởng của kích thước tài liệu đến hiệu năng hệ thống.

Các số liệu benchmark cụ thể được trình bày trong tài liệu [Retry, DLQ và Benchmark](./docs/03-retry-dlq-and-benchmark.md) và ảnh minh chứng tương ứng. Không suy rộng kết quả của các mẫu kiểm thử thành hiệu năng chung cho mọi loại tài liệu.

### 6. Xây dựng CloudFormation Template và tự động hóa

Xây dựng CloudFormation template tại `infra/template.yaml` nhằm mô tả các tài nguyên và cấu hình chính của hệ thống.

Thực hiện kiểm tra cú pháp và tính hợp lệ của template bằng lệnh `aws cloudformation validate-template`.

Kết quả kiểm tra thành công, AWS CLI trả về thông tin template và các tham số:

- `LabRoleArn`
- `ImageTag`
- `OwnerId`
- `ProjectName`

Bên cạnh đó, xây dựng script PowerShell `scripts/run_week3_lab.ps1` để tự động hóa một số thao tác:

- Kiểm tra CloudFormation template.
- Áp dụng S3 Bucket Policy yêu cầu HTTPS.
- Tạo hoặc cập nhật CloudWatch Dashboard.
- Tạo hoặc cập nhật CloudWatch Alarms.

Script đã được chạy thử trên môi trường Windows PowerShell và ghi nhận các thao tác hoàn tất.

**Giới hạn triển khai:** CloudFormation template đã được kiểm tra bằng `validate-template`; kết quả này không đồng nghĩa với việc toàn bộ tài nguyên đã được triển khai hoặc cập nhật thành công bằng CloudFormation Stack.

---

## Kết quả kiểm thử và minh chứng

Các kết quả chính được ghi nhận trong Tuần 3:

| Nội dung | Kết quả |
|---|---|
| CloudFormation Template | `validate-template` thành công. |
| S3 HTTPS Policy | Kiểm tra và xác nhận yêu cầu HTTP không bảo mật bị từ chối. |
| CloudWatch Dashboard | Tạo và cập nhật thành công. |
| CloudWatch Alarms | Hai Alarms ở trạng thái `OK` tại thời điểm chụp. |
| Worker Retry | CloudWatch Logs ghi nhận hai lần xử lý lỗi với file rỗng. |
| DLQ Handler | Ghi nhận sự kiện `DLQ_MESSAGE_PROCESSED`. |
| API với file lỗi | Trả về trạng thái `FAILED` cho `corrupt-real.docx`. |
| Benchmark | Ghi nhận thời gian xử lý theo ba nhóm kích thước. |
| PowerShell Automation | Script chạy hoàn tất các thao tác được thiết kế. |

### Danh mục ảnh minh chứng

| STT | Ảnh minh chứng | Nội dung |
|---:|---|---|
| 01 | [01-cfn-validate-and-s3-tls.png](./evidence/01-cfn-validate-and-s3-tls.png) | Kiểm tra CloudFormation và chính sách HTTPS của S3. |
| 02 | [02-cloudwatch-dashboard.png](./evidence/02-cloudwatch-dashboard.png) | CloudWatch Dashboard. |
| 03 | [03-cloudwatch-alarms.png](./evidence/03-cloudwatch-alarms.png) | Trạng thái hai CloudWatch Alarms. |
| 04 | [04-tc05-tc06-retry-dlq-logs.png](./evidence/04-tc05-tc06-retry-dlq-logs.png) | Log xử lý thông điệp tại DLQ Handler. |
| 05 | [05-tc06-status-and-api-failed.png](./evidence/05-tc06-status-and-api-failed.png) | Trạng thái `FAILED` được ghi trong S3 `status.json`. |
| 06 | [06-timing-benchmark-3-tiers.png](./evidence/06-timing-benchmark-3-tiers.png) | Kết quả đo thời gian theo ba nhóm kích thước. |
| 07 | [07-cloudformation-validate-template.png](./evidence/07-cloudformation-validate-template.png) | Kết quả kiểm tra CloudFormation Template thành công. |
| 08 | [08-tc05-worker-retry-logs.png](./evidence/08-tc05-worker-retry-logs.png) | CloudWatch Logs ghi nhận các lần Worker xử lý lỗi. |
| 09 | [09-tc06-api-result-failed.png](./evidence/09-tc06-api-result-failed.png) | API trả về trạng thái `FAILED` cho file DOCX bị hỏng. |
| 10 | [10-week3-automation-script.png](./evidence/10-week3-automation-script.png) | Kết quả chạy script tự động hóa bằng PowerShell. |
| 11 | [11-cloudwatch-dashboard-api-metrics.png](./evidence/11-cloudwatch-dashboard-api-metrics.png) | Dashboard sau khi điều chỉnh dimension API Gateway. |

---

## Sơ đồ và cấu hình giám sát

Dashboard CloudWatch được định nghĩa trong file:

- [CloudWatch Dashboard Configuration](./monitoring/dashboard.json)

Các cấu hình hạ tầng và tự động hóa:

- [CloudFormation Template](./infra/template.yaml)
- [PowerShell Automation Script](./scripts/run_week3_lab.ps1)

---

## Tài liệu và mã nguồn

Các tài liệu chi tiết của Tuần 3:

- [Giám sát hệ thống và CloudWatch Alarms](./docs/01-monitoring-and-alarms.md)
- [Tăng cường bảo mật S3](./docs/02-security-hardening.md)
- [Kiểm thử Retry, DLQ và Benchmark](./docs/03-retry-dlq-and-benchmark.md)
- [Infrastructure as Code và tự động hóa](./docs/04-iac-and-automation.md)
- [Phân công, thời lượng và khai báo AI](./docs/05-week3-assignment-and-time.md)
- [Kế hoạch Tuần 4](./docs/06-week4-plan.md)
- [Worklog Tuần 3](./docs/worklog.csv)

Tài liệu liên quan từ các tuần trước:

- [README Tuần 1](../week_1/README.md)
- [README Tuần 2](../week_2/README.md)
- [Nguồn dữ liệu và giao thức hệ thống](../docs/data-sources.md)

---

## Phân công và thời lượng Tuần 3

- **Người thực hiện:** Đào Nguyên Phương Thảo — MSSV `24110056`.
- **Tổng thời lượng:** `9.0 giờ`, đáp ứng yêu cầu tối thiểu 8 giờ.

Thời gian được phân bổ cho các nhóm công việc:

| Công việc | Thời lượng |
|---|---:|
| Xây dựng CloudWatch Dashboard và Alarms | 1.5 giờ |
| Tăng cường bảo mật S3 | 1.0 giờ |
| Kiểm thử Retry, DLQ và DLQ Handler | 2.0 giờ |
| Đo lường và phân tích Benchmark | 1.5 giờ |
| Xây dựng CloudFormation Template | 1.5 giờ |
| Viết script tự động hóa và hoàn thiện tài liệu | 1.5 giờ |
| **Tổng cộng** | **9.0 giờ** |

Chi tiết từng phiên làm việc được ghi trong [worklog.csv](./docs/worklog.csv).

---

## Khai báo sử dụng công cụ AI

- **Công cụ sử dụng:** ChatGPT.
- **Phần AI hỗ trợ:** Hỗ trợ tham khảo cách cấu hình CloudWatch Dashboard và Alarms; rà soát CloudFormation Template; hỗ trợ phân tích log Retry/DLQ; tham khảo cách viết PowerShell script và rà soát nội dung tài liệu.
- **Phần sinh viên tự thực hiện:** Thiết kế và điều chỉnh cấu hình; thao tác trực tiếp trên AWS Learner Lab; xây dựng và kiểm tra template; chạy script PowerShell; thực hiện các bài kiểm thử; thu thập và đối chiếu CloudWatch Logs, S3 status và kết quả API.

Sinh viên chịu trách nhiệm kiểm tra kết quả thực tế, hiểu và giải thích các cấu hình, mã nguồn cũng như minh chứng triển khai khi được yêu cầu.

---

## Định hướng Tuần 4

Các công việc dự kiến trong Tuần 4:

- Rà soát và hoàn thiện các chức năng chuyển đổi còn thiếu.
- Tiếp tục kiểm thử các trường hợp DOCX/XLSX và các định dạng đầu ra trong phạm vi đề tài.
- Đánh giá độ ổn định của Worker với các loại tài liệu và kích thước khác nhau.
- Hoàn thiện tài liệu kỹ thuật, kết quả kiểm thử và báo cáo tổng kết.
- Rà soát kiến trúc, bảo mật, chi phí và các giới hạn khi triển khai trên AWS Academy Learner Lab.

Chi tiết được trình bày trong [Kế hoạch Tuần 4](./docs/06-week4-plan.md).