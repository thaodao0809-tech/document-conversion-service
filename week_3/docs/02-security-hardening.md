# 02 — Rà Soát Và Tăng Cường Bảo Mật Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Region:** `us-east-1` (N. Virginia)

---

## 1. Bảng kiểm soát bảo mật theo dịch vụ

| Thành phần                                             | Biện pháp bảo mật                                                                                                                                                                                                     | Trạng thái                             |
| :------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | :--------------------------------------- |
| **IAM (`LabRole`)**                              | Dùng lại `arn:aws:iam::151055672046:role/LabRole`, không tạo IAM User hoặc Role mới.                                                                                                                              | Đã cấu hình từ Tuần 1              |
| **Amazon S3 (`doc-conversion-24110056`)**        | Bật đủ 4 cờ `Block Public Access`, mã hóa mặc định `AES256` (SSE-S3), bổ sung policy `DenyInsecureTransport` chặn yêu cầu có `aws:SecureTransport = false`.                                         | `PENDING_LAB` (áp bucket policy)      |
| **Amazon SQS (`doc-conversion-queue-24110056`)** | Giới hạn `Principal.Service` chỉ cho `s3.amazonaws.com` gửi tin (`sqs:SendMessage`), khóa điều kiện `aws:SourceArn` về bucket `doc-conversion-24110056` và `aws:SourceAccount = 151055672046`. | `PENDING_LAB` (đối chiếu policy)    |
| **Presigned URL & API (`doc-api-handler`)**      | Chỉ chấp nhận `.docx`, `.xlsx` và định dạng đích `pdf`, `png`, `jpg`; Presigned PUT/GET URL hết hạn sau `300s`; giới hạn tệp kiểm thử `≤ 20 MB`.                                           | Đã có trong `week_2/api/handler.py` |
| **Repository GitHub**                              | Chặn `.aws/`, `.env`, tệp tạm bằng `.gitignore`; không commit Access Key, Secret Key, Session Token hoặc Presigned URL còn hạn.                                                                             | Đã áp dụng                           |

---

## 2. Xác minh từ chối HTTP không mã hóa

- Lệnh kiểm tra sau khi áp bucket policy `DenyInsecureTransport`: gọi `curl -I` tới URL HTTP thường của đối tượng trong `doc-conversion-24110056` và xác nhận trả về `403 Forbidden` (`AccessDenied`).
- Kết quả thực tế: `PENDING_LAB`.