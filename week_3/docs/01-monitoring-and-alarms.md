# 01 — Giám Sát Tập Trung Và Cảnh Báo Với Amazon CloudWatch

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)

---

## 1. Cấu trúc CloudWatch Dashboard

Dashboard được xây dựng nhằm tập trung theo dõi hoạt động của các thành phần chính trong hệ thống chuyển đổi tài liệu, bao gồm Lambda, SQS và API Gateway.

| Thuộc tính | Giá trị |
|---|---|
| Tên Dashboard | `doc-conversion-week3-dashboard` |
| Số lượng Widget | 4 |
| Tệp cấu hình | [`monitoring/dashboard.json`](../monitoring/dashboard.json) |
| Ảnh Dashboard ban đầu | [`02-cloudwatch-dashboard.png`](../evidence/02-cloudwatch-dashboard.png) |
| Ảnh Dashboard sau khi điều chỉnh API Gateway | [`11-cloudwatch-dashboard-api-metrics.png`](../evidence/11-cloudwatch-dashboard-api-metrics.png) |

### 1.1. Các nhóm biểu đồ

Dashboard gồm 4 nhóm biểu đồ chính:

**1. Lambda Invocations & Errors**

Theo dõi số lượt gọi và số lỗi của các Lambda function:

- `doc-converter-worker`
- `doc-dlq-handler`
- `doc-api-handler`

Các chỉ số này hỗ trợ quan sát tần suất hoạt động và phát hiện lỗi trong quá trình xử lý tài liệu.

**2. Lambda Duration (ms)**

Theo dõi thời gian thực thi trung bình của các Lambda function.

Chỉ số Duration giúp đánh giá thời gian xử lý và nhận diện các trường hợp thực thi kéo dài, đặc biệt đối với Converter Worker có sử dụng LibreOffice.

**3. SQS Main & DLQ Visible Messages**

Theo dõi số lượng thông điệp trong hai hàng đợi:

- Main Queue: `doc-conversion-queue-24110056`.
- Dead Letter Queue: `doc-conversion-dlq-24110056`.

Các chỉ số được sử dụng để quan sát:

- `ApproximateNumberOfMessagesVisible`: số thông điệp đang chờ xử lý.
- `ApproximateNumberOfMessagesNotVisible`: số thông điệp hiện không hiển thị do đang được xử lý hoặc đang trong thời gian visibility timeout.

Việc theo dõi hai hàng đợi giúp nhận diện tình trạng tồn đọng thông điệp và các thông điệp lỗi được chuyển vào DLQ.

**4. API Gateway Requests & 4xx/5xx**

Theo dõi lưu lượng request và các chỉ số phản hồi lỗi HTTP của API Gateway `doc-conversion-api`.

Các chỉ số sử dụng:

- `Count`: số lượng request.
- `4XXError`: số phản hồi lỗi phía client.
- `5XXError`: số phản hồi lỗi phía server.

Trong quá trình cấu hình, dimension của API Gateway được điều chỉnh theo `ApiId` tương ứng với HTTP API `0b07pk26wc`.

Dữ liệu hiển thị phụ thuộc vào số lượng request và lỗi thực tế phát sinh trong khoảng thời gian quan sát. Việc cấu hình widget không đồng nghĩa tất cả chỉ số đều đã có dữ liệu tại mọi thời điểm.

---

## 2. Thiết lập CloudWatch Alarms

Thiết lập hai CloudWatch Alarms để theo dõi các tình huống cần chú ý trong quá trình vận hành hệ thống.

| Thuộc tính | DLQ Messages Alarm | Worker Errors Alarm |
|---|---|---|
| Tên Alarm | `doc-conversion-dlq-messages-alarm` | `doc-converter-worker-errors-alarm` |
| Namespace | `AWS/SQS` | `AWS/Lambda` |
| Metric | `ApproximateNumberOfMessagesVisible` | `Errors` |
| Tài nguyên | `doc-conversion-dlq-24110056` | `doc-converter-worker` |
| Statistic | `Maximum` | `Sum` |
| Điều kiện | `>= 1` | `>= 1` |
| Evaluation Periods | `1` | `1` |
| Period | `60 giây` | `300 giây` |
| Treat Missing Data | `notBreaching` | `notBreaching` |

### 2.1. DLQ Messages Alarm

Alarm `doc-conversion-dlq-messages-alarm` theo dõi số lượng thông điệp đang chờ trong Dead Letter Queue.

Điều kiện kích hoạt:

- Metric: `ApproximateNumberOfMessagesVisible`.
- Statistic: `Maximum`.
- Ngưỡng: lớn hơn hoặc bằng `1`.
- Period: `60` giây.
- Evaluation Periods: `1`.

Khi số lượng thông điệp đang chờ trong DLQ đạt ngưỡng, Alarm có thể chuyển sang trạng thái `ALARM` để cảnh báo về các tác vụ xử lý thất bại.

### 2.2. Worker Errors Alarm

Alarm `doc-converter-worker-errors-alarm` theo dõi số lượng lỗi phát sinh trong Lambda `doc-converter-worker`.

Điều kiện kích hoạt:

- Metric: `Errors`.
- Statistic: `Sum`.
- Ngưỡng: lớn hơn hoặc bằng `1`.
- Period: `300` giây.
- Evaluation Periods: `1`.

Alarm hỗ trợ phát hiện lỗi thực thi của Worker trong quá trình tiếp nhận và chuyển đổi tài liệu.

### 2.3. Kết quả xác minh

Cả hai Alarms đã được tạo và ghi nhận trạng thái `OK` tại thời điểm chụp minh chứng.

Ảnh minh chứng: [`03-cloudwatch-alarms.png`](../evidence/03-cloudwatch-alarms.png).

**Lưu ý:** Trạng thái `OK` cho biết điều kiện cảnh báo hiện tại không bị vi phạm. Đây không phải bằng chứng cho thấy cơ chế gửi thông báo SNS hoặc toàn bộ quy trình cảnh báo đã được kiểm thử. Tuần 3 tập trung vào việc tạo Alarm và theo dõi trạng thái trực tiếp trên AWS Console/CLI.

---

## 3. Chi phí và vận hành trên AWS Learner Lab

Việc cấu hình CloudWatch được thực hiện theo hướng tối giản để phù hợp với giới hạn tài nguyên và ngân sách của AWS Academy Learner Lab.

Các lựa chọn vận hành:

- Giới hạn Dashboard ở mức `4` Widget để tập trung vào những chỉ số quan trọng.
- Chỉ tạo `2` CloudWatch Alarms phục vụ theo dõi DLQ và lỗi của Converter Worker.
- Không cấu hình SNS email notification trong phạm vi Tuần 3 nhằm tránh phát sinh thêm thành phần cấu hình chưa cần thiết.
- Kiểm tra trạng thái Dashboard và Alarms trực tiếp trên AWS Console và AWS CLI.
- Sử dụng các khoảng thời gian quan sát phù hợp để đối chiếu dữ liệu CloudWatch với các lần kiểm thử thực tế.

Sau khi hoàn tất kiểm thử và thu thập minh chứng, các đối tượng thử nghiệm `week3-dlq-001` và `week3-dlq-002` trên S3 đã được dọn dẹp theo kế hoạch.

Phiên AWS Learner Lab được kết thúc sau khi hoàn tất các thao tác kiểm tra và lưu minh chứng cần thiết.

---

## 4. Danh mục minh chứng

Các ảnh minh chứng liên quan đến nội dung giám sát và cảnh báo:

| STT | Minh chứng | Nội dung |
|---:|---|---|
| 1 | [`02-cloudwatch-dashboard.png`](../evidence/02-cloudwatch-dashboard.png) | Dashboard CloudWatch với các nhóm biểu đồ giám sát. |
| 2 | [`03-cloudwatch-alarms.png`](../evidence/03-cloudwatch-alarms.png) | Danh sách hai Alarms và trạng thái `OK`. |
| 3 | [`11-cloudwatch-dashboard-api-metrics.png`](../evidence/11-cloudwatch-dashboard-api-metrics.png) | Dashboard sau khi điều chỉnh dimension API Gateway theo `ApiId`. |

---

## 5. Tệp cấu hình liên quan

- [CloudWatch Dashboard JSON](../monitoring/dashboard.json)
- [CloudFormation Template](../infra/template.yaml)
- [PowerShell Automation Script](../scripts/run_week3_lab.ps1)
- [README Tuần 3](../README.md)
- [Kết quả kiểm thử Retry, DLQ và Benchmark](./03-retry-dlq-and-benchmark.md)