# 02 — Tối ưu chi phí và dọn tài nguyên cuối đợt

## 1. Biện pháp tối ưu chi phí đã áp dụng

- **Lambda Converter Worker (`2048 MB`, timeout `180s`):** Đáp ứng yêu cầu tối thiểu `≥ 2 GB` cho LibreOffice headless mà không cấp dư bộ nhớ khi tải thực tế (`Max Memory Used` đo trong CloudWatch Logs: `467 MB` ở lần cold start đầu và `505 MB` ở các lần warm tiếp theo).
- **Tải tệp trực tiếp qua S3 Presigned PUT (`300s`):** Tránh đẩy dữ liệu nhị phân lớn đi qua API Gateway và API Handler Lambda.
- **SQS Visibility Timeout (`1080s = 6 × 180s`):** Ngăn hàng đợi giao lặp lại cùng một tệp lớn khi worker vẫn đang chuyển đổi.
- **Tách prefix `input/` – `output/` trên S3 và chỉ kiểm thử tệp `≤ 20 MB`:** Thuận tiện dọn tệp sau mỗi phiên. Việc chặn tệp vượt `20 MB` trong mã nguồn là hướng cải tiến tiếp theo.

## 2. Báo cáo chi phí cuối đợt (AWS Learner Lab)

| Dịch vụ                                  | Thông số sử dụng thực tế                                                                                                          |        Chi phí ghi nhận (USD)        |
| :----------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------- | :------------------------------------: |
| AWS Lambda (Container + API + DLQ)         | Worker `2048 MB` (cold start `Init Duration: 655.08–684.04 ms`, warm ~`2000 ms`), API Handler `256 MB`, DLQ Handler `128 MB` | Tính gộp trong hạn mức Learner Lab |
| Amazon ECR                                 | Repository `doc-converter-lambda` (`664.17 MB`, giữ image để chấm bài)                                                         | Tính gộp trong hạn mức Learner Lab |
| Amazon S3                                  | Bucket `doc-conversion-24110056` (đã xóa toàn bộ object sau phiên kiểm thử)                                                   | Tính gộp trong hạn mức Learner Lab |
| Amazon SQS & API Gateway                   | Hàng đợi chính + DLQ (đã purge sau phiên), HTTP API `doc-conversion-api` (`0b07pk26wc`)                                      | Tính gộp trong hạn mức Learner Lab |
| Amazon CloudWatch                          | Dashboard `doc-conversion-week3-dashboard` (4 widget), 2 Alarms và Logs                                                              | Tính gộp trong hạn mức Learner Lab |
| **Tổng chi phí đợt thực hành** | Đối chiếu trên thanh trạng thái AWS Learner Lab (`Account: 151055672046`, `us-east-1`, `No running instance`)               |       **`$0.4 / $50.0`**       |

> Ghi chú: Cổng AWS Academy Learner Lab chỉ hiển thị tổng chi phí lũy kế (`Used $0.4 of $50`), không tách riêng từng dòng hóa đơn theo dịch vụ.

## 3. Checklist dừng và dọn tài nguyên sau phiên

- [X] Xóa toàn bộ tệp kiểm thử tạm trong S3 (`s3://doc-conversion-24110056/input/` và `output/`, xác nhận `aws s3 ls` trống).
- [X] Chạy `aws sqs purge-queue` cho cả hàng đợi chính `doc-conversion-queue-24110056` và DLQ `doc-conversion-dlq-24110056`.
- [X] Rà soát ECR `doc-converter-lambda` (`664.17 MB`), giữ nguyên image index đang hoạt động để phục vụ chấm bài.
- [X] Xác nhận `No running instance` (không phát sinh EC2 instance hay EBS volume ngoài kiến trúc serverless) và tắt lại Event Source Mapping của `doc-converter-worker` về trạng thái `Disabled`.
- [X] Chụp ảnh xác nhận chi phí và trạng thái Event Source Mapping sau dọn dẹp (rõ `Account ID: 151055672046`, `us-east-1`, thời gian) và bấm **End Lab** sau khi hoàn tất phiên.

## 4. Ảnh minh chứng liên quan

- [04-learner-lab-cost.png](../evidence/04-learner-lab-cost.png) — Thanh trạng thái AWS Learner Lab ghi nhận `Used $0.4 of $50`, `AWSAccountId: 151055672046`, `us-east-1` và `No running instance`.
- [05-post-cleanup-verified.png](../evidence/05-post-cleanup-verified.png) — Event Source Mapping `9d81110e-e664-4099-adaa-785e3462ba39` ở trạng thái `Disabled`. Việc xóa object S3 và purge SQS được ghi nhận trong checklist, không có ảnh riêng.