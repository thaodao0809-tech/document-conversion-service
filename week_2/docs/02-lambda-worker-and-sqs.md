# 02 — Cấu hình Converter Worker Lambda, SQS và DLQ

## 1. Converter Worker Lambda

Converter Worker là thành phần thực hiện chuyển đổi tài liệu. Worker được đóng gói dưới dạng Lambda Container Image để sử dụng LibreOffice, Poppler và các bộ font cần thiết.

### 1.1. Cấu hình Lambda

| Thông số | Giá trị |
|---|---|
| Function Name | `doc-converter-worker` |
| Package Type | Container Image |
| Execution Role | `LabRole` |
| Memory | `2048 MB` |
| Timeout | `180 giây` |
| Ephemeral Storage | `1024 MB` |
| Architecture | `x86_64` |
| Bucket | `doc-conversion-24110056` |
| HOME | `/tmp` |
| TMPDIR | `/tmp` |

Các thông số memory, timeout và ephemeral storage được ghi nhận trong ảnh [08-lambda-worker-config.png](../evidence/08-lambda-worker-config.png).

Sau quá trình triển khai và cập nhật Container Image, Lambda `doc-converter-worker` được xác nhận có trạng thái `Active` và `LastUpdateStatus: Successful`.

### 1.2. Luồng xử lý trong `worker/app.py`

Worker nhận sự kiện từ SQS. Nội dung message chứa thông tin sự kiện S3, từ đó Worker xác định bucket và object key của file đầu vào.

Cấu trúc S3 key:

```text
input/{target_format}/{file_id}/{filename}
```

Quy trình xử lý:

1. Đọc từng record trong sự kiện SQS.
2. Giải mã body của message và trích xuất S3 event records.
3. Lấy bucket và object key của file đầu vào.
4. Kiểm tra cấu trúc object key.
5. Kiểm tra định dạng đầu ra thuộc `pdf`, `png`, `jpg`.
6. Kiểm tra phần mở rộng đầu vào thuộc `.docx`, `.xlsx`.
7. Tải file từ S3 về thư mục tạm `/tmp/{file_id}/in`.
8. Kiểm tra file có kích thước bằng 0 hay không.
9. Sử dụng LibreOffice headless để chuyển DOCX/XLSX sang PDF.
10. Nếu định dạng đích là PNG hoặc JPG, sử dụng `pdftoppm` để kết xuất từng trang PDF thành hình ảnh ở độ phân giải 150 DPI.
11. Upload các file kết quả lên S3.
12. Ghi `timing.json` và `status.json`.
13. Khi phát sinh lỗi chuyển đổi, ghi nhận thông tin lỗi và trạng thái `FAILED`.
14. Dọn dẹp thư mục tạm trong khối `finally`.

### 1.3. Kiểm tra dữ liệu đầu vào

Worker kiểm tra:

- Object key có đúng cấu trúc `input/{target_format}/{file_id}/{filename}` hay không.
- Định dạng đầu ra có nằm trong tập `pdf`, `png`, `jpg` hay không.
- Phần mở rộng đầu vào có thuộc `.docx`, `.xlsx` hay không.
- File tải về có rỗng hay không.

Worker hiện kiểm tra file rỗng 0 byte, nhưng chưa có cơ chế giới hạn dung lượng file 20 MB. Code cũng không thực hiện xác minh chữ ký nội dung (file signature) để đảm bảo nội dung thực tế đúng với phần mở rộng.

### 1.4. Chuyển đổi tài liệu

LibreOffice được gọi với các tham số headless và profile riêng cho từng `file_id`.

- Đầu vào DOCX/XLSX được chuyển thành PDF.
- Nếu `target_format = pdf`, Worker upload file PDF.
- Nếu `target_format = png`, Worker gọi `pdftoppm -png`.
- Nếu `target_format = jpg`, Worker gọi `pdftoppm -jpeg`.

Các file kết quả được lưu trong:

```text
output/{file_id}/
```

Nếu LibreOffice không tạo được file PDF đầu ra, Worker phát sinh lỗi chuyển đổi. Trường hợp này được ghi nhận trong CloudWatch Logs và được sử dụng để cập nhật trạng thái xử lý thất bại.

### 1.5. Timing và trạng thái

Worker sử dụng `time.perf_counter()` để ghi nhận ba khoảng thời gian:

| Trường | Ý nghĩa |
|---|---|
| `download` | Thời gian tải file đầu vào từ S3 |
| `convert` | Thời gian LibreOffice và Poppler thực hiện chuyển đổi |
| `upload` | Thời gian upload file kết quả lên S3 |

Các số liệu được ghi bằng mili-giây (`ms`) trong:

```text
output/{file_id}/timing.json
```

Trạng thái xử lý được ghi trong:

```text
output/{file_id}/status.json
```

Worker hỗ trợ ghi nhận các trạng thái:

- `COMPLETED`: Chuyển đổi thành công và các file kết quả được upload lên S3.
- `FAILED`: Quá trình chuyển đổi thất bại; thông tin lỗi được ghi nhận để API có thể trả về cho Client.

Trong trường hợp chuyển đổi thất bại, thông tin lỗi được lưu cùng trạng thái `FAILED`. API `GET /result/{file_id}` sử dụng thông tin trạng thái này để trả kết quả cho Client.

Lưu ý: thời gian ghi `timing.json` và `status.json` không nằm trong ba khoảng thời gian được ghi nhận ở trên.

### 1.6. Dọn dẹp thư mục tạm

Worker sử dụng khối `finally` để gọi:

```python
shutil.rmtree(work_dir, ignore_errors=True)
```

Cơ chế này dọn dẹp thư mục làm việc của `file_id` sau khi quá trình xử lý kết thúc, kể cả khi phát sinh exception.

## 2. Amazon SQS và S3 Event Notification

### 2.1. Main Queue

| Thuộc tính | Giá trị |
|---|---|
| Queue | `doc-conversion-queue-24110056` |
| Visibility Timeout | `1080 giây` |
| Worker Timeout | `180 giây` |
| Maximum Receives | `2` |

Ảnh [18-sqs-visibility-timeout-1080s.png](../evidence/18-sqs-visibility-timeout-1080s.png) ghi nhận Visibility Timeout là 1080 giây.

Giá trị này bằng 6 lần timeout của Worker:

```text
6 × 180 = 1080 giây
```

Visibility Timeout dài hơn thời gian timeout của Lambda nhằm hạn chế message xuất hiện trở lại trong hàng đợi khi lần xử lý trước chưa kết thúc.

### 2.2. Redrive Policy và Dead-Letter Queue

| Thuộc tính | Giá trị |
|---|---|
| Main Queue | `doc-conversion-queue-24110056` |
| Dead-Letter Queue | `doc-conversion-dlq-24110056` |
| Maximum Receives | `2` |

Ảnh [19-sqs-redrive-policy.png](../evidence/19-sqs-redrive-policy.png) ghi nhận Redrive Policy của Main Queue trỏ đến DLQ và Maximum Receives bằng 2.

Khi message được nhận và xử lý thất bại vượt quá giới hạn nhận được cấu hình, SQS có thể chuyển message sang DLQ theo Redrive Policy.

Ảnh [04-sqs-queues-config.png](../evidence/04-sqs-queues-config.png) và [05-sqs-monitoring.png](../evidence/05-sqs-monitoring.png) bổ sung minh chứng về queue và màn hình monitoring.

### 2.3. S3 Event Notification

Bucket được sử dụng:

```text
doc-conversion-24110056
```

Cấu hình Event Notification được ghi nhận trong [03c-s3-event-notification.png](../evidence/03c-s3-event-notification.png):

| Thuộc tính | Giá trị |
|---|---|
| Event Notification | `doc-upload-to-sqs` |
| Event Type | `s3:ObjectCreated:*` |
| Prefix Filter | `input/` |
| Destination | `doc-conversion-queue-24110056` |

Khi object mới được tạo trong prefix `input/`, S3 gửi event notification đến Main Queue.

### 2.4. SQS Event Source Mapping

Main Queue được cấu hình làm event source cho Lambda `doc-converter-worker`.

Ảnh [09-lambda-worker-trigger.png](../evidence/09-lambda-worker-trigger.png) ghi nhận trigger SQS của Worker ở trạng thái Enabled.

Khi có message mới, Lambda nhận message và xử lý sự kiện S3 tương ứng.

Nếu handler hoàn tất mà không phát sinh exception, message được xử lý theo cơ chế xác nhận của Lambda Event Source Mapping. Nếu xử lý phát sinh exception, message có thể được nhận lại theo cơ chế retry và cấu hình SQS.

Trong bài kiểm thử file DOCX bị hỏng, Worker ghi nhận lỗi chuyển đổi và phát sinh `RuntimeError`. CloudWatch Logs ghi nhận sự kiện `CONVERSION_FAILED` tương ứng với file đầu vào.

## 3. DLQ Handler Lambda

### 3.1. Tên Lambda theo evidence

Ảnh [07-lambda-functions.png](../evidence/07-lambda-functions.png) ghi nhận Lambda xử lý DLQ có tên:

```text
doc-dig-handler
```

Không sử dụng tên `doc-dlq-handler` trong báo cáo vì tên này không khớp với ảnh minh chứng.

Ảnh [20-lambda-dlq-handler-trigger.png](../evidence/20-lambda-dlq-handler-trigger.png) thể hiện Lambda `doc-dig-handler` được cấu hình trigger từ queue `doc-conversion-dlq-24110056`.

**Trạng thái trigger trong ảnh là `Enabling` tại thời điểm chụp.** Do đó, chưa thể dùng ảnh này để khẳng định trigger đã Enabled.

### 3.2. Mã nguồn DLQ Handler

Mã nguồn được đặt tại:

```text
week_2/dlq/dlq_handler.py
```

Theo thiết kế, Handler thực hiện các bước:

1. Đọc message từ SQS event.
2. Phân tích body chứa S3 event records.
3. Lấy bucket và object key của file nguồn.
4. Phân tích object key để lấy `target_format`, `file_id` và `filename`.
5. Ghi `output/{file_id}/status.json` với trạng thái `FAILED`.
6. Ghi thời điểm lỗi vào trường `failed_at` theo UTC.

Thông tin lỗi được ghi trong status object với nội dung cho biết quá trình chuyển đổi thất bại sau số lần retry tối đa và message đã được chuyển vào DLQ.

DLQ Handler là cơ chế xử lý bổ sung dành cho message được chuyển vào Dead-Letter Queue. Cơ chế này cần được phân biệt với việc Worker trực tiếp ghi nhận lỗi chuyển đổi trong quá trình xử lý.

### 3.3. Phân biệt code và trạng thái triển khai

Repository còn có hàm `dlq_handler()` trong `worker/app.py`. Tuy nhiên, file Lambda DLQ riêng được tổ chức tại `dlq/dlq_handler.py` và định nghĩa entrypoint là `handler`.

Không đồng nhất hai đoạn code này thành một Lambda function nếu chưa có bằng chứng cấu hình tương ứng.

### 3.4. Giới hạn kiểm thử DLQ

Trong evidence hiện có:

- Có ảnh cấu hình Main Queue và DLQ.
- Có ảnh Redrive Policy với Maximum Receives bằng 2.
- Có ảnh Lambda `doc-dig-handler` và trigger DLQ ở trạng thái `Enabling`.
- Có kết quả kiểm thử Worker phát hiện file lỗi và ghi trạng thái `FAILED`.

Tuy nhiên, chưa có evidence xác nhận một message lỗi thực tế đã đi hết luồng Main Queue → DLQ → DLQ Handler và cập nhật `status.json` thành `FAILED`.

Vì vậy, chỉ kết luận phần cấu hình và mã nguồn DLQ đã được chuẩn bị; chưa kết luận DLQ end-to-end đã kiểm thử thành công.

## 4. Kết quả kiểm thử xử lý file lỗi

### 4.1. Mục tiêu kiểm thử

Kiểm tra khả năng phát hiện file DOCX không hợp lệ, ghi nhận lỗi chuyển đổi và cập nhật trạng thái thất bại để Client có thể truy vấn kết quả thông qua API.

### 4.2. File kiểm thử

| Thuộc tính | Giá trị |
|---|---|
| Filename | `corrupt-real.docx` |
| File ID | `e76758e6-35b1-4669-ac22-04bc3b752c69` |
| Target format | `pdf` |
| HTTP Upload Status | `200` |

### 4.3. Kết quả CloudWatch Logs

CloudWatch Logs ghi nhận:

```json
{
    "event": "CONVERSION_STARTED",
    "bucket": "doc-conversion-24110056",
    "key": "input/pdf/e76758e6-35b1-4669-ac22-04bc3b752c69/corrupt-real.docx"
}
```

Sau đó Worker ghi nhận:

```json
{
    "event": "CONVERSION_FAILED",
    "file_id": "e76758e6-35b1-4669-ac22-04bc3b752c69",
    "error": "LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported."
}
```

CloudWatch tiếp tục ghi nhận `RuntimeError` với cùng nội dung lỗi.

Ảnh minh chứng: [24-test-corrupt-file-cloudwatch.png](../evidence/24-test-corrupt-file-cloudwatch.png).

### 4.4. Kết quả API

Sau khi Worker xử lý, API `GET /result/{file_id}` trả về:

```json
{
    "file_id": "e76758e6-35b1-4669-ac22-04bc3b752c69",
    "status": "FAILED",
    "error": "LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported.",
    "source_key": "input/pdf/e76758e6-35b1-4669-ac22-04bc3b752c69/corrupt-real.docx"
}
```

Ảnh minh chứng: [25-test-corrupt-file-api-failed.png](../evidence/25-test-corrupt-file-api-failed.png).

### 4.5. Đánh giá kết quả

Kết quả kiểm thử xác nhận:

- File DOCX lỗi được upload thành công lên S3.
- S3 Event Notification kích hoạt luồng xử lý thông qua SQS.
- Converter Worker nhận đúng file đầu vào.
- LibreOffice không tạo được PDF đầu ra và Worker ghi nhận lỗi.
- CloudWatch Logs ghi nhận `CONVERSION_FAILED`.
- API trả trạng thái `FAILED` cùng thông tin lỗi và source key tương ứng.

**Kết luận:** Kiểm thử phát hiện và ghi nhận trạng thái thất bại đối với file DOCX không hợp lệ đã thành công.

Kết quả này xác nhận cơ chế Worker ghi nhận lỗi chuyển đổi và API trả trạng thái `FAILED`. Không sử dụng kết quả này để khẳng định DLQ end-to-end đã được kiểm thử thành công.

## 5. Tổng kết

Converter Worker đã được triển khai trên AWS Lambda bằng Container Image và kết nối với Main Queue thông qua SQS Event Source Mapping.

Luồng S3 Event Notification → Main Queue → Worker đã được kiểm thử với file DOCX lỗi. Worker phát hiện lỗi chuyển đổi, ghi nhận trạng thái `FAILED` và API trả kết quả chính xác cho Client.

Phần cấu hình DLQ và DLQ Handler đã được mô tả riêng. Tuy nhiên, kiểm thử toàn bộ luồng Main Queue → DLQ → DLQ Handler vẫn chưa có evidence xác nhận thành công.

Các kết quả kiểm thử và minh chứng được tổng hợp trong `04-testing-and-evidence.md`.