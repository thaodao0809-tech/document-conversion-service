
# 06 — Kế Hoạch Chuyển Tiếp Sang Tuần 3

**Đề tài:** Document Format Conversion Service (`DOCX/XLSX → PDF, images` trên Lambda)
**Người phụ trách:** Đào Nguyên Phương Thảo — MSSV `24110056`

## Mục tiêu Tuần 3

Hoàn thiện lớp giám sát vận hành (Observability), chuẩn hóa hạ tầng dưới dạng mã (Infrastructure as Code), đánh giá hiệu năng tải thực tế và tổng kết dự án.

## Các hạng mục triển khai dự kiến

| Thứ tự | Công việc                                                                                                                                                                                                                                                          | Kết quả cần kiểm tra                                                                                     |
| :------: | :------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------------------------------------------------- |
|    1    | Xây dựng **CloudWatch Dashboard** theo dõi số lượng yêu cầu API (`2xx/4xx/5xx`), thời gian thực thi & lỗi của Worker Lambda, độ dài hàng đợi `doc-conversion-queue-24110056` và số bản tin rơi vào `doc-conversion-dlq-24110056`. | Dashboard hiển thị biểu đồ thời gian thực chính xác sau các đợt gửi tải thử nghiệm.          |
|    2    | Cấu hình **CloudWatch Alarms** cảnh báo khi có bản tin mới xuất hiện trong DLQ (`ApproximateNumberOfMessagesVisible >= 1`) hoặc khi tỷ lệ lỗi Lambda vượt ngưỡng.                                                                           | Alarm chuyển trạng thái `ALARM` khi mô phỏng lỗi chuyển đổi.                                      |
|    3    | Đóng gói cấu hình hạ tầng bằng **AWS SAM / CloudFormation template** để có thể tái triển khai nhanh toàn bộ kiến trúc.                                                                                                                       | Template validate thành công (`sam validate` / `aws cloudformation validate-template`).                |
|    4    | Thực hiện đo hiệu năng (Benchmark) dựa trên dữ liệu `timing.json` (`download`, `convert`, `upload`) với các nhóm kích thước file khác nhau (`< 1 MB`, `1–5 MB`, `5–20 MB`) và bổ sung kịch bản dọn dẹp tài nguyên an toàn.  | Bảng phân tích độ trễ trung bình và hướng dẫn cleanup tránh phát sinh chi phí ngoài ý muốn. |
