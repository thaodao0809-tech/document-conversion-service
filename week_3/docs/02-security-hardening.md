# 02 — Rà Soát Và Tăng Cường Bảo Mật Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)

---

## 1. Mục tiêu rà soát bảo mật

Trong Tuần 3, tiến hành rà soát các cấu hình bảo mật của hệ thống Document Format Conversion Service nhằm hạn chế truy cập trái phép, bảo vệ dữ liệu lưu trữ và tránh để lộ thông tin xác thực trong repository.

Các nội dung rà soát tập trung vào:

- Quyền truy cập và vai trò thực thi IAM.
- Cấu hình bảo mật của Amazon S3.
- Chính sách gửi thông điệp vào Amazon SQS.
- Cơ chế cấp Presigned URL và kiểm tra dữ liệu đầu vào tại API.
- Quản lý thông tin nhạy cảm trong repository GitHub.

---

## 2. Bảng kiểm soát bảo mật theo dịch vụ

| Thành phần | Biện pháp bảo mật | Trạng thái |
|---|---|---|
| **IAM (`LabRole`)** | Sử dụng IAM Role có sẵn của AWS Academy Learner Lab. Không tạo IAM User hoặc Role mới trong phạm vi triển khai. | Kế thừa cấu hình từ các tuần trước. |
| **Amazon S3 (`doc-conversion-24110056`)** | Bật đủ 4 tùy chọn Block Public Access; sử dụng mã hóa mặc định SSE-S3 (`AES256`); áp dụng Bucket Policy `DenyInsecureTransport` để từ chối yêu cầu không sử dụng HTTPS. | Đã áp dụng và kiểm tra yêu cầu HTTP bị từ chối với HTTP 403. |
| **Amazon SQS (`doc-conversion-queue-24110056`)** | Trong CloudFormation Template, mô tả chính sách giới hạn dịch vụ gửi thông điệp, kết hợp điều kiện `aws:SourceArn` và `aws:SourceAccount`. | Có cấu hình trong IaC; không xem đây là bằng chứng độc lập cho cấu hình thực tế trên SQS nếu chưa đối chiếu AWS Console/CLI. |
| **Presigned URL và API (`doc-api-handler`)** | Kiểm tra phần mở rộng `.docx`, `.xlsx` và định dạng đầu ra `pdf`, `png`, `jpg`; Presigned URL có thời hạn 300 giây. | Kế thừa mã nguồn API Handler từ Tuần 2. |
| **Giới hạn dữ liệu đầu vào** | Phạm vi kiểm thử tài liệu được giới hạn ở mức không quá 20 MB. | Giới hạn trong phạm vi kiểm thử của dự án. |
| **Repository GitHub** | Không đưa thư mục `.aws/`, tệp `.env`, thông tin xác thực AWS, Session Token hoặc Presigned URL còn hiệu lực vào repository. | Áp dụng trong quá trình quản lý mã nguồn. |

---

## 3. Tăng cường bảo mật Amazon S3

### 3.1. Cấu hình Block Public Access

Bucket `doc-conversion-24110056` được cấu hình đầy đủ bốn tùy chọn Block Public Access nhằm hạn chế khả năng truy cập công khai ngoài ý muốn.

### 3.2. Mã hóa dữ liệu lưu trữ

Sử dụng cơ chế mã hóa mặc định phía máy chủ SSE-S3 với thuật toán `AES256`.

Cấu hình này hỗ trợ bảo vệ dữ liệu được lưu trữ trong bucket, bao gồm tài liệu đầu vào và kết quả chuyển đổi.

### 3.3. Bucket Policy DenyInsecureTransport

Bổ sung Bucket Policy với điều kiện `aws:SecureTransport = false` để từ chối các yêu cầu sử dụng kết nối HTTP không mã hóa.

Chính sách được áp dụng cho bucket `doc-conversion-24110056`.

Tệp cấu hình liên quan:

- [CloudFormation Template](../infra/template.yaml)
- [PowerShell Automation Script](../scripts/run_week3_lab.ps1)

### 3.4. Kiểm thử từ chối HTTP

Thực hiện kiểm tra bằng `curl.exe -I` tới đối tượng S3 thông qua giao thức HTTP:

`http://doc-conversion-24110056.s3.amazonaws.com/output/test-001/status.json`

Kết quả ghi nhận:

| Thuộc tính | Kết quả |
|---|---|
| Giao thức | HTTP |
| Tài nguyên | S3 Object |
| HTTP Status | `403 Forbidden` |
| Server | `AmazonS3` |

Kết quả HTTP 403 xác nhận yêu cầu truy cập không sử dụng HTTPS bị từ chối theo chính sách bảo mật đã áp dụng.

Ảnh minh chứng: [01-cfn-validate-and-s3-tls.png](../evidence/01-cfn-validate-and-s3-tls.png).

---

## 4. Rà soát chính sách Amazon SQS

Đối với luồng sự kiện S3 → SQS, CloudFormation Template mô tả chính sách giới hạn quyền gửi thông điệp vào Main Queue.

Các điều kiện bảo mật được sử dụng:

- `Principal.Service`: giới hạn principal là dịch vụ AWS được chỉ định.
- `sqs:SendMessage`: giới hạn hành động gửi thông điệp.
- `aws:SourceArn`: giới hạn nguồn gửi theo ARN của bucket `doc-conversion-24110056`.
- `aws:SourceAccount`: giới hạn tài khoản AWS nguồn là `151055672046`.

Mục tiêu là hạn chế việc dịch vụ hoặc tài nguyên không thuộc phạm vi dự án gửi thông điệp vào hàng đợi.

**Lưu ý:** Đây là nội dung chính sách được mô tả trong CloudFormation Template. Việc kiểm tra template thành công không tự động chứng minh policy đã được triển khai lên tài nguyên SQS thực tế.

Tệp cấu hình: [CloudFormation Template](../infra/template.yaml).

---

## 5. Rà soát Presigned URL và API Handler

API Handler tại `week_2/api/handler.py` được tiếp tục sử dụng trong Tuần 3.

Các biện pháp kiểm tra đầu vào và giới hạn truy cập đã có:

- Chỉ chấp nhận phần mở rộng `.docx` và `.xlsx`.
- Chỉ chấp nhận các định dạng đầu ra `pdf`, `png`, `jpg`.
- Sử dụng Presigned PUT URL để client tải file trực tiếp lên S3.
- Sử dụng Presigned GET URL để client tải kết quả.
- Thời hạn Presigned URL là `300` giây.

Việc sử dụng URL có thời hạn giúp giới hạn khoảng thời gian mà đường dẫn được cấp có thể sử dụng.

Các kiểm tra đầu vào tại API giúp hạn chế yêu cầu không phù hợp với phạm vi chức năng của hệ thống.

Mã nguồn liên quan: [API Handler Tuần 2](../../week_2/api/handler.py).

---

## 6. Bảo vệ thông tin xác thực trong GitHub

Trong quá trình quản lý repository, cần bảo đảm các thông tin nhạy cảm không bị đưa vào mã nguồn công khai hoặc lịch sử commit.

Các nội dung cần loại trừ:

- Thư mục `.aws/` chứa thông tin cấu hình AWS CLI.
- Tệp `.env` chứa biến môi trường hoặc thông tin nhạy cảm.
- AWS Access Key và Secret Access Key.
- AWS Session Token của Learner Lab.
- Presigned URL còn hiệu lực.
- Các tệp tạm chứa dữ liệu xác thực.

Các tệp cấu hình và mã nguồn được lưu trong repository cần sử dụng placeholder hoặc tham số môi trường thay vì ghi trực tiếp thông tin xác thực.

**Lưu ý bảo mật:** Không chụp hoặc đưa nội dung Access Key, Secret Key, Session Token vào ảnh minh chứng hay tài liệu báo cáo. Nếu thông tin xác thực đã bị lộ, cần xử lý theo quy trình thu hồi hoặc thay thế credential tương ứng.

---

## 7. Kết quả rà soát

Các nội dung đã thực hiện trong Tuần 3:

| STT | Nội dung | Kết quả |
|---:|---|---|
| 1 | Rà soát IAM Role | Tiếp tục sử dụng `LabRole` của Learner Lab. |
| 2 | Kiểm tra S3 Block Public Access | Duy trì cấu hình chặn truy cập công khai. |
| 3 | Kiểm tra S3 Encryption | Sử dụng SSE-S3 (`AES256`). |
| 4 | Bổ sung S3 HTTPS Policy | Đã áp dụng và kiểm tra HTTP trả về 403. |
| 5 | Rà soát SQS Policy | Có nội dung chính sách trong CloudFormation Template. |
| 6 | Rà soát Presigned URL và API | Kế thừa kiểm tra đầu vào và thời hạn URL từ API Handler Tuần 2. |
| 7 | Bảo vệ thông tin xác thực | Không đưa credential và Session Token vào repository. |

---

## 8. Danh mục minh chứng và tài liệu liên quan

**Ảnh minh chứng:**

- [01-cfn-validate-and-s3-tls.png](../evidence/01-cfn-validate-and-s3-tls.png) — Kiểm tra CloudFormation và xác minh yêu cầu HTTP bị từ chối.

**Tệp cấu hình:**

- [CloudFormation Template](../infra/template.yaml)
- [PowerShell Automation Script](../scripts/run_week3_lab.ps1)
- [API Handler Tuần 2](../../week_2/api/handler.py)
- [README Tuần 3](../README.md)

---

## 9. Kết luận

Trong Tuần 3, hệ thống được rà soát và tăng cường một số biện pháp bảo mật quan trọng, tập trung vào bảo vệ dữ liệu trên S3, hạn chế truy cập qua HTTP, kiểm soát nguồn gửi thông điệp SQS và bảo vệ thông tin xác thực trong repository.

Kết quả kiểm thử HTTP 403 là minh chứng thực tế cho chính sách từ chối kết nối không mã hóa trên S3. Các cấu hình còn lại được phân biệt theo trạng thái triển khai, kế thừa từ Tuần 2 hoặc mới được mô tả trong CloudFormation Template nhằm bảo đảm tính chính xác khi đánh giá kết quả thực hiện.