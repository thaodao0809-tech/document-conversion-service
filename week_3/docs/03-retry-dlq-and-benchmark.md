# 03 — Xác Minh Retry → DLQ, Đo Hiệu Năng Và Dọn Dẹp Tài Nguyên Tuần 3

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)

---

## 1. Kết quả xác minh TC-05 / TC-06 (Retry → DLQ → DLQ Handler)

Trong phiên kiểm thử ngày `23/12/2026`, tiến hành kiểm tra cơ chế Retry và xử lý thông điệp lỗi của hệ thống.

Các thao tác đã thực hiện:

- Bật lại Event Source Mapping cho `doc-converter-worker` và `doc-dlq-handler`.
- Cập nhật Container Image của `doc-dlq-handler` sang digest mới để khắc phục lỗi `Runtime.HandlerNotFound` do cấu hình trước đó còn tham chiếu image cũ.
- Tạm điều chỉnh `VisibilityTimeout` của Main Queue `doc-conversion-queue-24110056` xuống `200` giây để quan sát các lần xử lý lại.
- Sau khi kiểm thử, khôi phục `VisibilityTimeout` về `1080` giây.

### 1.1. Lựa chọn dữ liệu kiểm thử

Ban đầu, sử dụng tệp văn bản thuần đổi phần mở rộng thành `corrupt.docx` để kiểm tra lỗi chuyển đổi. Tuy nhiên, LibreOffice vẫn có thể đọc nội dung này như văn bản và tạo PDF.

Kết quả ghi nhận:

- Sự kiện: `CONVERSION_OK`.
- Download: `115 ms`.
- Convert: `10522 ms`.
- Upload: `77 ms`.

Do đó, sử dụng tệp rỗng `0 byte` với mã kiểm thử `week3-dlq-002` để tạo ngoại lệ có kiểm soát:

`ValueError: Empty file (0 bytes).`

### 1.2. Kết quả kiểm thử

| Mã ca | Kịch bản kiểm thử | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| **TC-05** | Upload tệp rỗng `empty.docx` vào `input/pdf/week3-dlq-002/empty.docx`. | Worker ghi nhận hai lần xử lý lỗi. Lần đầu khoảng `16:21:15 UTC`, lần tiếp theo khoảng `16:24:35 UTC`. Cả hai lần đều phát sinh `ValueError: Empty file (0 bytes).` Sau số lần nhận tối đa được cấu hình (`maxReceiveCount = 2`), thông điệp được chuyển sang DLQ. | Đạt theo log Worker và kết quả kiểm tra DLQ. |
| **TC-06** | Theo dõi DLQ và kiểm tra hoạt động của `doc-dlq-handler`. | CloudWatch Logs ghi nhận `DLQ_MESSAGE_PROCESSED` với `message_id = 77f2e777-cb87-4919-b7c7-2786619f7116` và `file_id = week3-dlq-002`. | Đạt theo log DLQ Handler. |

Ảnh minh chứng:

- [04-tc05-tc06-retry-dlq-logs.png](../evidence/04-tc05-tc06-retry-dlq-logs.png) — Log xử lý thông điệp tại DLQ Handler.
- [08-tc05-worker-retry-logs.png](../evidence/08-tc05-worker-retry-logs.png) — Log hai lần Worker xử lý lỗi.

### 1.3. Lưu ý về trạng thái S3 và API của TC-06

Trong quá trình đối chiếu sau kiểm thử:

- Ảnh [`05-tc06-status-and-api-failed.png`](../evidence/05-tc06-status-and-api-failed.png) ghi nhận nội dung `status.json` có trạng thái `FAILED`.
- Tuy nhiên, khi kiểm tra lại S3, đối tượng thuộc `output/week3-dlq-002/` không còn tồn tại.
- Gọi API `GET /result/week3-dlq-002` tại thời điểm kiểm tra sau đó trả về `404 file_id not found`.

Vì vậy, không sử dụng kết quả này để khẳng định API đã trả về `FAILED` cho `week3-dlq-002`.

Để kiểm tra riêng khả năng API phản ánh lỗi chuyển đổi, sử dụng một lần kiểm thử khác với file `corrupt-real.docx`.

Thông tin lần kiểm thử API độc lập:

| Thuộc tính | Giá trị |
|---|---|
| Tên file | `corrupt-real.docx` |
| File ID | `e76758e6-35b1-4669-ac22-04bc3b752c69` |
| Định dạng đầu ra | `pdf` |
| Kết quả API | `FAILED` |
| Thông báo lỗi | `LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported.` |

Ảnh minh chứng: [09-tc06-api-result-failed.png](../evidence/09-tc06-api-result-failed.png).

Đây là hai trường hợp kiểm thử riêng biệt: TC-06 xác minh log DLQ Handler, còn lần kiểm thử `corrupt-real.docx` xác minh khả năng API trả trạng thái thất bại.

---

## 2. Kết quả đo hiệu năng (`timing.json`) theo ba nhóm dung lượng

Tiến hành đo thời gian xử lý tài liệu DOCX sang PDF bằng `doc-converter-worker` với cấu hình RAM `2048 MB`.

Ba tệp DOCX mẫu được tạo tự động với các mức dung lượng khác nhau:

- Nhóm 1: `week3-bench-small` — `0.18 MB`.
- Nhóm 2: `week3-bench-mid` — khoảng `2.0 MB`.
- Nhóm 3: `week3-bench-large` — `7.81 MB`.

Thời gian được ghi nhận trong `timing.json`, bao gồm ba công đoạn:

- `download`: tải tài liệu đầu vào từ S3.
- `convert`: chuyển đổi tài liệu bằng LibreOffice.
- `upload`: tải kết quả lên S3.

### 2.1. Bảng kết quả Benchmark

| Nhóm dung lượng | Mã chạy / Tệp mẫu | Số mẫu | Download (ms) | Convert (ms) | Upload (ms) | Tổng (ms) | Trạng thái |
|---|---|---:|---:|---:|---:|---:|---|
| Nhóm 1 (`< 1 MB`) | `week3-bench-small` (`bench-small.docx`, `0.18 MB`) | 1 | 157 | 8494 | 91 | 8742 | Đạt |
| Nhóm 2 (`1–5 MB`) | `week3-bench-mid` (`bench-mid.docx`, `~2.0 MB`) | 1 | 197 | 3078 | 40 | 3315 | Đạt |
| Nhóm 3 (`5–20 MB`) | `week3-bench-large` (`bench-large.docx`, `7.81 MB`) | 1 | 216 | 3348 | 41 | 3605 | Đạt |

Ảnh minh chứng: [06-timing-benchmark-3-tiers.png](../evidence/06-timing-benchmark-3-tiers.png).

### 2.2. Nhận xét kết quả

**Thời gian Download:**

Thời gian tải tài liệu tăng theo kích thước file:

- Nhóm 1: `157 ms`.
- Nhóm 2: `197 ms`.
- Nhóm 3: `216 ms`.

Kết quả phù hợp với xu hướng dung lượng dữ liệu đầu vào tăng thì thời gian tải có thể tăng.

**Thời gian Convert:**

Mẫu `week3-bench-small` có thời gian chuyển đổi `8494 ms`, cao hơn hai mẫu còn lại (`3078 ms` và `3348 ms`).

Một nguyên nhân có thể là chi phí khởi tạo môi trường hoặc LibreOffice profile ở lượt chạy đầu tiên trên container mới. Vì vậy, không thể kết luận rằng file nhỏ luôn mất nhiều thời gian chuyển đổi hơn file lớn.

**Thời gian Upload:**

Thời gian upload của ba mẫu lần lượt là `91 ms`, `40 ms` và `41 ms`.

### 2.3. Giới hạn của phép đo

Mỗi nhóm dung lượng chỉ có một mẫu kiểm thử. Do đó, kết quả được sử dụng để quan sát và so sánh trong phạm vi thử nghiệm Tuần 3, chưa đủ cơ sở để xác định thời gian xử lý trung bình hoặc đưa ra kết luận thống kê cho toàn bộ hệ thống.

Các lần chạy tiếp theo nên sử dụng nhiều mẫu cho mỗi nhóm, đồng thời tách lượt khởi tạo môi trường khỏi các lượt đo ổn định để tăng độ tin cậy.

---

## 3. Dọn dẹp tài nguyên sau phiên Lab

Sau khi hoàn tất kiểm thử và thu thập ảnh minh chứng, tiến hành dọn dẹp các dữ liệu thử nghiệm và khôi phục cấu hình hàng đợi.

| STT | Nhóm tài nguyên | Thao tác | Trạng thái |
|---:|---|---|---|
| 1 | Các đối tượng thử nghiệm trên S3 | Xóa dữ liệu thử nghiệm thuộc `week3-dlq-001`, `week3-dlq-002`, `week3-bench-small`, `week3-bench-mid`, `week3-bench-large` trong các prefix input/output tương ứng. | Đã thực hiện |
| 2 | Main Queue `doc-conversion-queue-24110056` | Khôi phục `VisibilityTimeout` từ `200` giây về `1080` giây, tương ứng `6 × 180` giây. | Đã thực hiện |
| 3 | CloudWatch Dashboard và Alarms | Giữ lại Dashboard `doc-conversion-week3-dashboard` và hai Alarms phục vụ giám sát trong các tuần tiếp theo. | Đã thực hiện |
| 4 | AWS Academy Learner Lab | Kết thúc phiên Lab sau khi hoàn tất kiểm thử và lưu minh chứng. | Đã thực hiện |

---

## 4. Tổng kết kết quả Tuần 3

Các nội dung chính đã thực hiện:

- Ghi nhận hai lần Worker xử lý lỗi với tệp DOCX rỗng.
- Xác minh thông điệp lỗi được chuyển đến DLQ và DLQ Handler ghi nhận `DLQ_MESSAGE_PROCESSED`.
- Kiểm tra riêng trạng thái lỗi qua API bằng một file DOCX bị hỏng khác.
- Đo thời gian xử lý DOCX sang PDF theo ba nhóm dung lượng.
- Khôi phục cấu hình Visibility Timeout của Main Queue.
- Dọn dẹp dữ liệu thử nghiệm trên S3.
- Giữ lại các tài nguyên CloudWatch phục vụ giám sát.

Các kết quả trên cung cấp cơ sở đánh giá khả năng xử lý lỗi, theo dõi hoạt động và hiệu năng của hệ thống trong phạm vi kiểm thử Tuần 3.

---

## 5. Tài liệu và minh chứng liên quan

**Ảnh minh chứng:**

- [04-tc05-tc06-retry-dlq-logs.png](../evidence/04-tc05-tc06-retry-dlq-logs.png)
- [05-tc06-status-and-api-failed.png](../evidence/05-tc06-status-and-api-failed.png)
- [06-timing-benchmark-3-tiers.png](../evidence/06-timing-benchmark-3-tiers.png)
- [08-tc05-worker-retry-logs.png](../evidence/08-tc05-worker-retry-logs.png)
- [09-tc06-api-result-failed.png](../evidence/09-tc06-api-result-failed.png)

**Tài liệu kỹ thuật:**

- [README Tuần 3](../README.md)
- [Giám sát và cảnh báo CloudWatch](./01-monitoring-and-alarms.md)
- [Rà soát và tăng cường bảo mật](./02-security-hardening.md)
- [CloudFormation Template](../infra/template.yaml)
- [CloudWatch Dashboard Configuration](../monitoring/dashboard.json)
- [PowerShell Automation Script](../scripts/run_week3_lab.ps1)