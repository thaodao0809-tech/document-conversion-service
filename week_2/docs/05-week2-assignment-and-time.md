# 05 — Phân Công, Tổng Hợp Thời Gian và Khai Báo Sử Dụng AI (Tuần 2)

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo
- **MSSV:** `24110056`
- **Giai đoạn:** Tuần 2

**Chỉ tiêu kế hoạch Tuần 2:** Tối thiểu `8.0 giờ`.

**Tổng thời gian thực hiện thực tế Tuần 2:** **`10.5 giờ`**, đạt **`131.25%`** kế hoạch.

---

## 1. Bảng tổng hợp phân bổ thời gian theo nhóm công việc

| STT | Nhóm nhiệm vụ | Thời gian (giờ) | Tỷ trọng | Minh chứng liên quan |
|:---:|---|:---:|:---:|---|
| 1 | Xây dựng `Dockerfile`, cấu hình môi trường chuyển đổi và font tiếng Việt; build Container Image và push lên Amazon ECR. | `2.5` | `23.8%` | `worker/Dockerfile`, tài liệu cấu hình Container và ECR |
| 2 | Triển khai Converter Worker Lambda; tích hợp LibreOffice, xử lý chuyển đổi tài liệu và quản lý tệp tạm. | `2.5` | `23.8%` | `worker/app.py`, tài liệu Worker và SQS |
| 3 | Cấu hình SQS Main Queue, điều chỉnh Visibility Timeout lên `1080s`, thiết lập S3 Event Notification và cấu hình Dead Letter Queue. | `2.0` | `19.0%` | Cấu hình Amazon SQS, Amazon S3 và tài liệu triển khai |
| 4 | Phát triển API Handler Lambda và tích hợp API Gateway với các endpoint upload, truy vấn kết quả. | `2.0` | `19.0%` | Mã nguồn API Handler, tài liệu API Gateway và Endpoints |
| 5 | Kiểm thử luồng chuyển đổi, kiểm thử tích hợp API, xác minh kết quả đầu ra, kiểm thử xử lý tệp lỗi và hoàn thiện tài liệu kỹ thuật. | `1.5` | `14.3%` | `docs/04-testing-and-evidence.md`, `docs/worklog.csv` |
| **Tổng** | **Toàn bộ hạng mục Tuần 2** | **`10.5`** | **`100%`** | **Chi tiết các phiên làm việc được ghi nhận trong `docs/worklog.csv`.** |

### Nhận xét

Tổng thời gian thực hiện trong Tuần 2 là `10.5 giờ`, vượt chỉ tiêu kế hoạch tối thiểu `8.0 giờ`.

Tỷ lệ hoàn thành thời gian theo kế hoạch:

`(10.5 / 8.0) × 100% = 131.25%`.

Các công việc tập trung vào việc xây dựng môi trường chuyển đổi tài liệu bằng Container Image, triển khai Lambda Worker, cấu hình cơ chế xử lý bất đồng bộ thông qua S3 và SQS, đồng thời phát triển API Gateway để cung cấp chức năng tải tệp lên và truy vấn kết quả.

Ngoài ra, hệ thống được kiểm thử với tài liệu hợp lệ và tài liệu DOCX bị hỏng nhằm xác minh khả năng xử lý thành công cũng như phát hiện lỗi chuyển đổi.

## 2. Khai báo công cụ AI đã sử dụng (AI Usage Declaration)

### 2.1. Công cụ AI sử dụng

- **Tên công cụ:** ChatGPT.
- **Nhà cung cấp:** OpenAI.
- **Mục đích:** Hỗ trợ tra cứu kỹ thuật, giải thích lỗi, rà soát mã nguồn và hoàn thiện tài liệu dự án.

### 2.2. Phạm vi sử dụng AI

ChatGPT được sử dụng trong quá trình thực hiện dự án với các mục đích hỗ trợ sau:

- Tra cứu và giải thích các thành phần môi trường cần thiết để xây dựng Container Image chạy LibreOffice trên AWS Lambda.
- Hỗ trợ tìm hiểu cách cài đặt thư viện hệ thống, font tiếng Việt và các công cụ phục vụ chuyển đổi tài liệu.
- Giải thích cách xử lý sự kiện S3 được gửi thông qua SQS và cách tích hợp SQS với Lambda Worker.
- Hỗ trợ rà soát logic xử lý tệp, quản lý thư mục tạm trong `/tmp` và xử lý lỗi trong quá trình chuyển đổi.
- Hỗ trợ phân tích lỗi khi kiểm thử API upload, Presigned URL và truy vấn kết quả.
- Hỗ trợ phân tích kết quả kiểm thử tài liệu DOCX bị hỏng, trạng thái `FAILED` và log lỗi trên CloudWatch.
- Rà soát cách trình bày tài liệu Markdown, bảng kiểm thử và danh mục ảnh minh chứng.

### 2.3. Cam kết tự thực hiện và kiểm chứng

Sinh viên chịu trách nhiệm về quá trình thực hiện dự án, bao gồm:

- Tự tìm hiểu và lựa chọn kiến trúc triển khai phù hợp với yêu cầu đề tài.
- Trực tiếp thực hiện việc xây dựng, cấu hình và kiểm thử các thành phần của hệ thống.
- Trực tiếp thao tác trên AWS Console tại Region `us-east-1`.
- Kiểm tra kết quả chuyển đổi thông qua các tệp đầu ra trên Amazon S3 và kết quả trả về từ API Gateway.
- Kiểm tra log xử lý trên CloudWatch để đối chiếu trạng thái thành công hoặc thất bại của Worker.
- Đối chiếu các thông tin kỹ thuật, cấu hình và kết quả kiểm thử trước khi đưa vào báo cáo.

Các nội dung do AI hỗ trợ chỉ được sử dụng sau khi được sinh viên xem xét, điều chỉnh và kiểm chứng. AI đóng vai trò là công cụ hỗ trợ, không thay thế quá trình thực hiện, đánh giá và chịu trách nhiệm của sinh viên.

Sinh viên chịu trách nhiệm về tính chính xác của mã nguồn, cấu hình triển khai, kết quả kiểm thử và nội dung báo cáo.

## 3. Tổng kết Tuần 2

Trong Tuần 2, dự án tập trung chuyển từ giai đoạn chuẩn bị hạ tầng sang triển khai các thành phần xử lý chính.

Các hạng mục công việc đã thực hiện bao gồm:

- Xây dựng môi trường chuyển đổi tài liệu bằng Docker và LibreOffice.
- Build Container Image và triển khai lên Amazon ECR.
- Triển khai và cấu hình Lambda Worker để xử lý yêu cầu chuyển đổi.
- Thiết lập luồng xử lý bất đồng bộ S3 → SQS → Lambda Worker.
- Cấu hình SQS Main Queue, Visibility Timeout và Redrive Policy cho DLQ.
- Phát triển API Handler Lambda và tích hợp API Gateway với các chức năng upload, truy vấn kết quả.
- Kiểm thử upload, chuyển đổi tài liệu, truy vấn kết quả và xử lý trường hợp tài liệu bị hỏng.

Kết quả kiểm thử được ghi nhận thông qua trạng thái xử lý, các tệp đầu ra trên Amazon S3, log CloudWatch và phản hồi từ API Gateway.

Đối với xử lý lỗi, hệ thống đã ghi nhận khả năng phát hiện tài liệu DOCX bị hỏng: Worker phát sinh sự kiện `CONVERSION_FAILED` trên CloudWatch và API trả về trạng thái `FAILED` cùng thông báo lỗi tương ứng.

Tuy nhiên, luồng Retry → DLQ → DLQ Handler chưa có đủ evidence để xác nhận kiểm thử end-to-end thành công. Nội dung này được ghi nhận là phần chưa xác nhận, không xem là chức năng đã kiểm thử hoàn tất.

Tổng thời gian thực hiện trong Tuần 2 đạt **`10.5 giờ`**, tương đương **`131.25%`** chỉ tiêu kế hoạch tối thiểu `8.0 giờ`.

Nhìn chung, Tuần 2 đã hoàn thành các hạng mục triển khai chính của hệ thống chuyển đổi tài liệu trên AWS Lambda và ghi nhận được các kết quả kiểm thử tương ứng với evidence thực tế.