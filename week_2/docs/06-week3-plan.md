# 06 — Kế Hoạch Chuyển Tiếp Sang Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Người thực hiện:** Đào Nguyên Phương Thảo
- **MSSV:** `24110056`
- **Giai đoạn:** Kế hoạch Tuần 3

---

## 1. Mục tiêu Tuần 3

Tuần 3 tập trung hoàn thiện khả năng giám sát, đánh giá hiệu năng và chuẩn hóa hạ tầng của hệ thống Document Format Conversion Service.

Các mục tiêu chính:

- Xây dựng hệ thống giám sát tập trung bằng Amazon CloudWatch để theo dõi hoạt động của API Gateway, Lambda và SQS.
- Thiết lập cảnh báo khi hệ thống phát sinh lỗi hoặc có thông điệp được chuyển vào Dead Letter Queue (DLQ).
- Chuẩn hóa cấu hình hạ tầng bằng Infrastructure as Code (IaC), hướng đến khả năng tái triển khai hệ thống.
- Thực hiện đo lường hiệu năng chuyển đổi tài liệu dựa trên dữ liệu thời gian xử lý thực tế.
- Xây dựng hướng dẫn dọn dẹp tài nguyên AWS nhằm hạn chế phát sinh chi phí không cần thiết.

---

## 2. Các hạng mục triển khai dự kiến

| STT | Nhóm công việc | Nội dung triển khai | Kết quả cần đạt |
|:---:|---|---|---|
| 1 | Giám sát hệ thống bằng CloudWatch Dashboard | Xây dựng Dashboard theo dõi số lượng yêu cầu API, tỷ lệ phản hồi HTTP 2xx/4xx/5xx, thời gian thực thi và lỗi của Lambda Worker, số lượng thông điệp trong SQS Main Queue và DLQ. | Dashboard hiển thị được các chỉ số vận hành quan trọng, hỗ trợ theo dõi hoạt động hệ thống sau các lần kiểm thử. |
| 2 | Thiết lập CloudWatch Alarms | Cấu hình cảnh báo khi số lượng thông điệp tồn đọng trong DLQ đạt hoặc vượt ngưỡng 1; thiết lập cảnh báo khi Lambda phát sinh lỗi vượt ngưỡng cho phép. | Alarm có khả năng chuyển sang trạng thái `ALARM` khi điều kiện cảnh báo được thỏa mãn. |
| 3 | Chuẩn hóa hạ tầng bằng Infrastructure as Code | Xây dựng AWS SAM hoặc CloudFormation template mô tả các tài nguyên chính như S3, SQS, Lambda, API Gateway và các cấu hình liên quan. | Template có cấu trúc hợp lệ, vượt qua bước kiểm tra cú pháp và có thể sử dụng làm cơ sở tái triển khai hạ tầng. |
| 4 | Đánh giá hiệu năng và quản lý tài nguyên | Thu thập dữ liệu `timing.json`, phân nhóm tệp theo kích thước `< 1 MB`, `1–5 MB`, `5–20 MB`; phân tích thời gian tải xuống, chuyển đổi và tải kết quả lên. Đồng thời xây dựng quy trình dọn dẹp tài nguyên sau kiểm thử. | Có bảng tổng hợp thời gian xử lý theo từng nhóm kích thước tệp và hướng dẫn cleanup tài nguyên AWS an toàn. |

---

## 3. Phương pháp thực hiện và tiêu chí đánh giá

### 3.1. Giám sát hệ thống

Sử dụng Amazon CloudWatch để tổng hợp các chỉ số từ những dịch vụ đang vận hành:

- **API Gateway:** Số lượng yêu cầu, mã phản hồi và độ trễ.
- **AWS Lambda:** Số lần gọi hàm, thời gian thực thi, lỗi và số lần bị giới hạn tài nguyên.
- **Amazon SQS:** Số lượng thông điệp đang chờ xử lý, thông điệp đang được xử lý và thông điệp trong DLQ.

Các chỉ số được tổ chức trên một CloudWatch Dashboard để thuận tiện theo dõi và đánh giá.

### 3.2. Cảnh báo vận hành

Thiết lập CloudWatch Alarms cho các tình huống:

- DLQ có ít nhất một thông điệp chưa được xử lý.
- Lambda Worker phát sinh lỗi vượt ngưỡng cấu hình.
- Các chỉ số vận hành bất thường cần được theo dõi trong quá trình kiểm thử.

Việc kiểm thử cảnh báo cần sử dụng kịch bản mô phỏng lỗi có kiểm soát và xác minh trạng thái Alarm trên CloudWatch.

### 3.3. Chuẩn hóa hạ tầng bằng mã

Sử dụng AWS SAM hoặc AWS CloudFormation để mô tả các thành phần hạ tầng của dự án.

Phạm vi dự kiến bao gồm:

- Amazon S3 Bucket.
- Amazon SQS Main Queue và Dead Letter Queue.
- AWS Lambda API Handler và Converter Worker.
- Amazon API Gateway.
- Các cấu hình sự kiện, quyền truy cập và liên kết giữa các dịch vụ.

Template cần được kiểm tra trước khi sử dụng để hạn chế lỗi cấu hình khi tái triển khai.

### 3.4. Đánh giá hiệu năng chuyển đổi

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

Đối với mỗi nhóm, tổng hợp thời gian xử lý trung bình và so sánh tỷ trọng thời gian giữa các giai đoạn tải xuống, chuyển đổi và tải kết quả.

Chỉ đưa ra kết luận hiệu năng sau khi có đủ dữ liệu kiểm thử thực tế.

### 3.5. Dọn dẹp và quản lý chi phí

Xây dựng danh sách tài nguyên cần kiểm tra và dọn dẹp sau khi hoàn thành kiểm thử, bao gồm:

- Các tệp đầu vào và đầu ra thử nghiệm trên S3.
- Các thông điệp còn tồn đọng trong SQS và DLQ.
- Các tài nguyên giám sát được tạo riêng cho kiểm thử.
- Các tài nguyên AWS không còn sử dụng.

Việc dọn dẹp cần thực hiện có kiểm soát, tránh xóa nhầm dữ liệu hoặc tài nguyên cần thiết cho báo cáo và các lần kiểm thử tiếp theo.

---

## 4. Kết quả bàn giao dự kiến

| STT | Sản phẩm bàn giao | Nội dung |
|:---:|---|---|
| 1 | CloudWatch Dashboard | Dashboard giám sát các dịch vụ chính của hệ thống. |
| 2 | CloudWatch Alarms | Các cảnh báo vận hành cho Lambda và DLQ. |
| 3 | Infrastructure as Code | AWS SAM hoặc CloudFormation template mô tả hạ tầng. |
| 4 | Báo cáo Benchmark | Bảng phân tích thời gian chuyển đổi theo kích thước tệp. |
| 5 | Tài liệu Cleanup | Hướng dẫn kiểm tra và dọn dẹp tài nguyên AWS an toàn. |
| 6 | Ảnh minh chứng Tuần 3 | Ảnh chụp cấu hình, kết quả kiểm thử và các sản phẩm bàn giao. |

---

## 5. Định hướng hoàn thiện dự án

Sau khi hoàn thành các hạng mục Tuần 3, dự án hướng đến việc có đầy đủ ba phần:

1. **Chức năng:** Hệ thống hỗ trợ tải lên, chuyển đổi tài liệu và truy vấn kết quả thông qua API.
2. **Vận hành:** Có khả năng giám sát, cảnh báo và xử lý thông điệp lỗi.
3. **Tái triển khai và đánh giá:** Hạ tầng được mô tả bằng mã, có dữ liệu đánh giá hiệu năng và hướng dẫn quản lý tài nguyên.

Các nội dung trong tài liệu này là kế hoạch triển khai dự kiến. Kết quả thực tế sẽ được cập nhật sau khi từng hạng mục được thực hiện và kiểm chứng.