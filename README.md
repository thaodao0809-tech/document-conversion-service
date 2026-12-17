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
| [`week_3/`](./week_3/) | Dự kiến hoàn thiện giám sát CloudWatch Logs/Metrics, cấu hình Alarms, IaC, tăng cường theo dõi lỗi và đo hiệu năng. | Chưa thực hiện |
| [`week_4/`](./week_4/) | Dự kiến kiểm thử tổng thể với file ≤ 20 MB, corrupt files, đo thời gian theo định dạng, tối ưu chi phí, dọn dẹp tài nguyên, hoàn thiện báo cáo và video demo. | Chưa thực hiện |

---

## 3. Nhật ký tiến độ đã xác minh

- **Tuần 1 — Hoàn thành:** Nghiên cứu các dịch vụ AWS cần thiết (Lambda Container Image, ECR, S3, SQS, API Gateway) và các giới hạn của AWS Learner Lab. Thiết kế kiến trúc xử lý bất đồng bộ sử dụng S3 Presigned URL, SQS và DLQ; xây dựng sơ đồ hệ thống; khởi tạo hạ tầng nền tảng tại region `us-east-1` bằng execution role `LabRole` có sẵn và gắn tag `Project`/`Owner`.  
  *(Chi tiết xem tại thư mục [`week_1/`](./week_1/)).*

- **Tuần 2 — Hoàn thành:** Xây dựng và push Lambda Container Image tích hợp LibreOffice, Poppler và font Unicode lên ECR; triển khai Converter Worker Lambda; cấu hình S3 Event Notification, SQS và DLQ; triển khai API Handler Lambda và API Gateway với hai endpoint `POST /upload` và `GET /result/{file_id}`. Đã kiểm thử đầu-cuối thành công luồng DOCX → PDF thông qua API Gateway và xác nhận kết quả `COMPLETED`. Chức năng xử lý DLQ đã được cấu hình nhưng chưa kiểm thử đầu-cuối bằng thông điệp lỗi thực tế.  
  *(Chi tiết xem tại thư mục [`week_2/`](./week_2/)).*

- **Tuần 3 — Chưa thực hiện:** Dự kiến hoàn thiện giám sát, cảnh báo, tự động hóa triển khai và phân tích hiệu năng.

- **Tuần 4 — Chưa thực hiện:** Dự kiến kiểm thử tổng thể, đánh giá giới hạn xử lý, tối ưu chi phí, dọn dẹp tài nguyên và hoàn thiện sản phẩm.

---

## 4. Quy tắc bảo mật và minh bạch AI

### 4.1. Bảo mật thông tin

- Không lưu trữ `Access Key`, `Secret Key`, `Session Token`, Presigned URL còn hiệu lực hoặc thông tin xác thực nhạy cảm trong repository.
- Không công khai các thông tin có thể cấp quyền truy cập vào tài nguyên AWS.
- Các tệp kiểm thử và kết quả được lưu trữ theo cấu trúc S3 đã thiết kế; không bật quyền truy cập công khai cho bucket nếu không có yêu cầu cụ thể.

### 4.2. Minh bạch sử dụng AI

- **Công cụ AI sử dụng:** ChatGPT.
- **Phạm vi hỗ trợ:** Tra cứu và tham khảo cách cài đặt thư viện hệ thống, font Unicode trên Amazon Linux 2023; hỗ trợ rà soát lỗi trong Dockerfile và mã nguồn xử lý; hỗ trợ kiểm tra tính nhất quán của kiến trúc, câu chữ và định dạng tài liệu.
- **Phần sinh viên trực tiếp thực hiện:** Thiết kế và điều chỉnh kiến trúc; triển khai, cấu hình tài nguyên trên AWS Learner Lab; build và push Container Image; viết và chỉnh sửa mã nguồn; thực hiện kiểm thử thực tế và đối chiếu kết quả trên AWS.

Sinh viên chịu trách nhiệm đối với các quyết định thiết kế, cấu hình, mã nguồn và kết quả triển khai; đồng thời có khả năng giải thích các nội dung đã thực hiện khi được yêu cầu.