# 02 — Tối ưu chi phí và dọn tài nguyên cuối đợt

## 1. Biện pháp tối ưu chi phí đã áp dụng

- **Lambda Converter Worker (`2048 MB`, timeout `180s`):** Đáp ứng yêu cầu tối thiểu `≥ 2 GB` cho LibreOffice headless mà không cấp dư bộ nhớ khi tải thực tế chưa cần đến mức cao hơn.
- **Tải tệp trực tiếp qua S3 Presigned PUT (`300s`):** Tránh đẩy dữ liệu nhị phân lớn đi qua API Gateway và API Handler Lambda.
- **SQS Visibility Timeout (`1080s = 6 × 180s`):** Ngăn hàng đợi giao lặp lại cùng một tệp lớn khi worker vẫn đang chuyển đổi.
- **Giới hạn đầu vào `≤ 20 MB` và tách prefix `input/` – `output/` trên S3:** Hạn chế thời gian chạy kéo dài và thuận tiện dọn tệp kiểm thử sau mỗi phiên.

## 2. Báo cáo chi phí cuối đợt (AWS Learner Lab)

| Dịch vụ | Thông số sử dụng thực tế | Chi phí ghi nhận (USD) |
| :--- | :--- | :---: |
| AWS Lambda (Container + API + DLQ) | `[CHÈN_SỐ_LƯỢT_VÀ_GB_S]` | `[CHÈN_USD]` |
| Amazon ECR | `[CHÈN_DUNG_LƯỢNG_IMAGE_GB]` | `[CHÈN_USD]` |
| Amazon S3 | `[CHÈN_DUNG_LƯỢNG_VÀ_REQUEST]` | `[CHÈN_USD]` |
| Amazon SQS & API Gateway | `[CHÈN_SỐ_REQUEST]` | `[CHÈN_USD]` |
| Amazon CloudWatch | Dashboard (4 widget) + 2 Alarms + Logs | `[CHÈN_USD]` |
| **Tổng chi phí đợt thực hành** | Đối chiếu trên trang AWS Learner Lab | **`[CHÈN_TỔNG_USD]`** |

## 3. Checklist dừng và dọn tài nguyên sau phiên

- [ ] Xóa các tệp kiểm thử tạm trong S3 (`input/`, `output/`).
- [ ] Xác nhận hàng đợi SQS chính và DLQ còn `0` message tồn đọng.
- [ ] Rà soát và xóa các image tag cũ không còn sử dụng trong ECR (ghi rõ trạng thái nếu giữ image cuối để chấm bài).
- [ ] Xác nhận không phát sinh EC2 instance hay EBS volume ngoài kiến trúc serverless.
- [ ] Chụp ảnh xác nhận sau dọn dẹp (thấy rõ `Account ID`, `us-east-1`, thời gian) và bấm **End Lab** khi hoàn tất quay demo.