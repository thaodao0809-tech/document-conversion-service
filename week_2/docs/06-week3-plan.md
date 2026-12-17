# 06 — Kế Hoạch Chuyển Tiếp Sang Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Người thực hiện:** Đào Nguyên Phương Thảo
- **MSSV:** `24110056`
- **Giai đoạn:** Kế hoạch Tuần 3

---

## 1. Mục tiêu Tuần 3

Tuần 3 tập trung hoàn thiện khả năng giám sát, đánh giá hiệu năng, chuẩn hóa hạ tầng và quản lý tài nguyên của hệ thống Document Format Conversion Service.

Các mục tiêu chính:

- Xây dựng hệ thống giám sát tập trung bằng Amazon CloudWatch để theo dõi hoạt động của API Gateway, Lambda và SQS.
- Thiết lập cảnh báo khi hệ thống phát sinh lỗi hoặc có thông điệp được chuyển vào Dead Letter Queue (DLQ).
- Kiểm thử và xác minh luồng xử lý Retry, DLQ và DLQ Handler.
- Chuẩn hóa cấu hình hạ tầng bằng Infrastructure as Code (IaC), hướng đến khả năng tái triển khai hệ thống.
- Thực hiện đo lường hiệu năng chuyển đổi tài liệu dựa trên dữ liệu thời gian xử lý thực tế.
- Xây dựng hướng dẫn dọn dẹp tài nguyên AWS nhằm hạn chế phát sinh chi phí không cần thiết.

---

## 2. Các hạng mục triển khai dự kiến

| STT | Nhóm công việc | Nội dung triển khai | Kết quả cần đạt |
|:---:|---|---|---|
| 1 | Giám sát hệ thống bằng CloudWatch Dashboard | Xây dựng Dashboard theo dõi số lượng yêu cầu API, tỷ lệ phản hồi HTTP 2xx/4xx/5xx, thời gian thực thi và lỗi của Lambda Worker, số lượng thông điệp trong SQS Main Queue và DLQ. | Dashboard hiển thị được các chỉ số vận hành quan trọng, hỗ trợ theo dõi hoạt động hệ thống sau các lần kiểm thử. |
| 2 | Thiết lập CloudWatch Alarms | Cấu hình cảnh báo khi số lượng thông điệp tồn đọng trong DLQ đạt hoặc vượt ngưỡng 1; thiết lập cảnh báo khi Lambda phát sinh lỗi vượt ngưỡng cho phép. | Alarm có khả năng chuyển sang trạng thái `ALARM` khi điều kiện cảnh báo được thỏa mãn. |
| 3 | Kiểm thử Retry và DLQ | Thực hiện kịch bản lỗi có kiểm soát để xác minh quá trình Retry, chuyển thông điệp sang DLQ và kích hoạt DLQ Handler. | Có evidence xác nhận các bước xử lý lỗi và kết quả hoạt động của DLQ Handler. |
| 4 | Chuẩn hóa hạ tầng bằng Infrastructure as Code | Xây dựng AWS SAM hoặc CloudFormation template mô tả các tài nguyên chính như S3, SQS, Lambda, API Gateway và các cấu hình liên quan. | Template có cấu trúc hợp lệ, vượt qua bước kiểm tra cú pháp và có thể sử dụng làm cơ sở tái triển khai hạ tầng. |
| 5 | Đánh giá hiệu năng và quản lý tài nguyên | Thu thập dữ liệu `timing.json`, phân nhóm tệp theo kích thước `< 1 MB`, `1–5 MB`, `5–20 MB`; phân tích thời gian tải xuống, chuyển đổi và tải kết quả lên. Đồng thời xây dựng quy trình dọn dẹp tài nguyên sau kiểm thử. | Có bảng tổng hợp thời gian xử lý theo từng nhóm kích thước tệp và hướng dẫn cleanup tài nguyên AWS an toàn. |

---

## 3. Phương pháp thực hiện và tiêu chí đánh giá

### 3.1. Giám sát hệ thống

Sử dụng Amazon CloudWatch để tổng hợp các chỉ số từ những dịch vụ đang vận hành:

- **API Gateway:** Số lượng yêu cầu, mã phản hồi và độ trễ.
- **AWS Lambda:** Số lần gọi hàm, thời gian thực thi, lỗi và số lần bị giới hạn tài nguyên.
- **Amazon SQS:** Số lượng thông điệp đang chờ xử lý, thông điệp đang được xử lý và thông điệp trong DLQ.

Các chỉ số được tổ chức trên một CloudWatch Dashboard để thuận tiện theo dõi và đánh giá.

Tiêu chí đánh giá:

- Dashboard hiển thị được các chỉ số phù hợp với từng dịch vụ.
- Dữ liệu được cập nhật sau các lần kiểm thử.
- Có ảnh minh chứng Dashboard sau khi cấu hình.

### 3.2. Cảnh báo vận hành

Thiết lập CloudWatch Alarms cho các tình huống:

- DLQ có ít nhất một thông điệp đang chờ xử lý.
- Lambda Worker phát sinh lỗi vượt ngưỡng cấu hình.
- Các chỉ số vận hành bất thường cần được theo dõi trong quá trình kiểm thử.

Việc kiểm thử cảnh báo cần sử dụng kịch bản mô phỏng lỗi có kiểm soát và xác minh trạng thái Alarm trên CloudWatch.

Tiêu chí đánh giá:

- Alarm được tạo với metric và điều kiện phù hợp.
- Alarm chuyển sang trạng thái `ALARM` khi điều kiện được thỏa mãn.
- Có evidence ghi nhận trạng thái cảnh báo và quá trình xác minh.

### 3.3. Kiểm thử Retry và DLQ

Trong Week 2, hệ thống đã ghi nhận Worker phát hiện tệp DOCX bị hỏng, phát sinh `CONVERSION_FAILED` trên CloudWatch và API trả về trạng thái `FAILED`. Tuy nhiên, chưa có evidence xác nhận toàn bộ luồng Retry → DLQ → DLQ Handler hoạt động thành công.

Do đó, Week 3 sẽ tiếp tục kiểm thử:

- Xác minh số lần nhận lại thông điệp theo cấu hình Redrive Policy.
- Kiểm tra việc chuyển thông điệp vượt quá số lần nhận cho phép sang DLQ.
- Kiểm tra trigger và hoạt động của DLQ Handler.
- Đối chiếu log CloudWatch và trạng thái thông điệp trong SQS.

Tiêu chí đánh giá:

- Có evidence về quá trình Retry.
- Có thông điệp thực tế xuất hiện trong DLQ sau khi vượt ngưỡng nhận.
- DLQ Handler được kích hoạt và có log xử lý tương ứng.
- Kết quả kiểm thử được ghi nhận rõ ràng, không đánh đồng cấu hình với kết quả vận hành thực tế.

### 3.4. Chuẩn hóa hạ tầng bằng mã

Sử dụng AWS SAM hoặc AWS CloudFormation để mô tả các thành phần hạ tầng của dự án.

Phạm vi dự kiến bao gồm:

- Amazon S3 Bucket.
- Amazon SQS Main Queue và Dead Letter Queue.
- AWS Lambda API Handler và Converter Worker.
- Amazon API Gateway.
- Các cấu hình sự kiện, quyền truy cập và liên kết giữa các dịch vụ.

Template cần được kiểm tra trước khi sử dụng để hạn chế lỗi cấu hình khi tái triển khai.

Tiêu chí đánh giá:

- Template có cấu trúc hợp lệ.
- Các tài nguyên và quan hệ phụ thuộc chính được mô tả đầy đủ.
- Vượt qua bước kiểm tra template.
- Có thể sử dụng làm cơ sở triển khai lại trong môi trường phù hợp.

### 3.5. Đánh giá hiệu năng chuyển đổi

Sử dụng dữ liệu thời gian xử lý được ghi nhận trong `timing.json`, gồm:

- `download`: Thời gian tải tệp đầu vào.
- `convert`: Thời gian thực hiện chuyển đổi.
- `upload`: Thời gian tải kết quả lên S3.

Phân loại dữ liệu kiểm thử theo ba nhóm kích thước:

| Nhóm | Kích thước tệp |
|---|---|
| Nhóm 1 | Nhỏ hơn `1 MB` |
| Nhóm 2 | Từ `1 MB` đến `5 MB` |
| Nhóm 3 | Từ `5 MB` đến `20 MB` |

Đối với mỗi nhóm, tổng hợp:

- Số lượng mẫu kiểm thử.
- Thời gian tải xuống trung bình.
- Thời gian chuyển đổi trung bình.
- Thời gian tải kết quả lên trung bình.
- Tổng thời gian xử lý trung bình.

So sánh tỷ trọng thời gian giữa các giai đoạn tải xuống, chuyển đổi và tải kết quả để xác định công đoạn chiếm nhiều thời gian nhất.

Chỉ đưa ra kết luận hiệu năng sau khi có đủ dữ liệu kiểm thử thực tế. Không sử dụng một lần chạy đơn lẻ để đại diện cho hiệu năng của toàn bộ hệ thống.

### 3.6. Dọn dẹp và quản lý chi phí

Xây dựng danh sách tài nguyên cần kiểm tra và dọn dẹp sau khi hoàn thành kiểm thử, bao gồm:

- Các tệp đầu vào và đầu ra thử nghiệm trên S3.
- Các thông điệp còn tồn đọng trong SQS và DLQ.
- Các CloudWatch Dashboard, Alarm và log group được tạo riêng cho kiểm thử.
- Các tài nguyên AWS không còn sử dụng.
- Các Container Image hoặc phiên bản thử nghiệm không còn cần thiết trong ECR.

Việc dọn dẹp cần thực hiện có kiểm soát, tránh xóa nhầm dữ liệu hoặc tài nguyên cần thiết cho báo cáo và các lần kiểm thử tiếp theo.

Trước khi xóa tài nguyên, cần kiểm tra mối quan hệ phụ thuộc và xác nhận tài nguyên đó không còn được sử dụng.

---

## 4. Kết quả bàn giao dự kiến

| STT | Sản phẩm bàn giao | Nội dung |
|:---:|---|---|
| 1 | CloudWatch Dashboard | Dashboard giám sát các dịch vụ chính của hệ thống. |
| 2 | CloudWatch Alarms | Các cảnh báo vận hành cho Lambda và DLQ. |
| 3 | Kết quả kiểm thử Retry và DLQ | Evidence xác minh quá trình Retry, chuyển thông điệp sang DLQ và hoạt động của DLQ Handler. |
| 4 | Infrastructure as Code | AWS SAM hoặc CloudFormation template mô tả hạ tầng. |
| 5 | Báo cáo Benchmark | Bảng phân tích thời gian chuyển đổi theo kích thước tệp. |
| 6 | Tài liệu Cleanup | Hướng dẫn kiểm tra và dọn dẹp tài nguyên AWS an toàn. |
| 7 | Ảnh minh chứng Tuần 3 | Ảnh chụp cấu hình, kết quả kiểm thử và các sản phẩm bàn giao. |

---

## 5. Định hướng hoàn thiện dự án

Sau khi hoàn thành các hạng mục Tuần 3, dự án hướng đến việc hoàn thiện ba khía cạnh chính:

1. **Chức năng:** Hệ thống hỗ trợ tải lên, chuyển đổi tài liệu và truy vấn kết quả thông qua API.
2. **Vận hành:** Có khả năng giám sát, cảnh báo và kiểm tra quy trình xử lý thông điệp lỗi thông qua Retry và DLQ.
3. **Tái triển khai và đánh giá:** Hạ tầng được mô tả bằng mã, có dữ liệu đánh giá hiệu năng và hướng dẫn quản lý tài nguyên.

Các nội dung trong tài liệu này là kế hoạch triển khai dự kiến. Kết quả thực tế sẽ được cập nhật sau khi từng hạng mục được thực hiện và kiểm chứng.

---