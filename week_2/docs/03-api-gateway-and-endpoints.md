# 03 — Đặc tả API Gateway và API Handler Lambda

## 1. Kiến trúc giao tiếp qua S3 Presigned URLs

Hệ thống sử dụng mô hình **S3 Presigned URL** để Client truyền dữ liệu trực tiếp đến Amazon S3 thay vì gửi toàn bộ nội dung tệp qua API Gateway.

Cách tiếp cận này giúp giảm lượng dữ liệu đi qua API Gateway và phù hợp với kiến trúc xử lý tài liệu bất đồng bộ.

Quy trình giao tiếp gồm ba bước:

1. **Yêu cầu URL tải lên:** Client gửi metadata của tệp đến `POST /upload`. API Handler Lambda kiểm tra thông tin đầu vào, tạo `file_id`, khởi tạo trạng thái xử lý và cấp Presigned PUT URL có thời hạn 300 giây.
2. **Tải tệp lên S3:** Client sử dụng Presigned PUT URL để tải nội dung tệp trực tiếp vào S3 theo cấu trúc `input/{target_format}/{file_id}/{filename}`.
3. **Truy vấn kết quả:** Client gọi `GET /result/{file_id}` để kiểm tra trạng thái xử lý. Khi hoàn tất, API cấp Presigned GET URL để tải tệp kết quả.

**Lưu ý:** Giới hạn dung lượng 20 MB chưa được enforce trong source code API Handler Lambda. Vì vậy, không xem đây là giới hạn kỹ thuật đã được triển khai.

## 2. Đặc tả chi tiết các Endpoint

### 2.1. Endpoint `POST /upload`

**Chức năng:** Tiếp nhận metadata, kiểm tra thông tin tệp, tạo mã định danh và cấp URL tải tệp lên S3.

**Request Body (JSON):**

```json
{
  "filename": "bao-cao-thuc-tap.docx",
  "target_format": "pdf"
}
```

**Quy tắc kiểm tra dữ liệu:**

Theo logic xử lý trong API Handler:

- `filename` phải được cung cấp.
- Phần mở rộng đầu vào chỉ chấp nhận `.docx` hoặc `.xlsx`.
- `target_format` chỉ chấp nhận `pdf`, `png`, `jpg`.
- Nếu dữ liệu không hợp lệ, API trả về HTTP 400.

API kiểm tra phần mở rộng tệp, không thực hiện xác minh file signature.

**Thao tác với S3:**

Sau khi kiểm tra dữ liệu thành công, API Handler Lambda:

- Tạo `file_id` bằng UUID.
- Tạo S3 object key theo cấu trúc `input/{target_format}/{file_id}/{filename}`.
- Tạo Presigned PUT URL có thời hạn 300 giây.
- Khởi tạo `output/{file_id}/status.json` với trạng thái `PROCESSING`.

**Response thành công — `200 OK`:**

```json
{
  "file_id": "<generated-uuid>",
  "upload_url": "<presigned-s3-put-url>",
  "expires_in": 300
}
```

Trong đó:

- `file_id`: Mã định danh của yêu cầu chuyển đổi.
- `upload_url`: URL cho phép Client tải tệp trực tiếp lên S3.
- `expires_in`: Thời hạn sử dụng URL, tính bằng giây.

**Upload trực tiếp lên S3:**

Sau khi nhận response, Client sử dụng `upload_url` để gửi HTTP PUT chứa nội dung tệp trực tiếp đến S3.

Ảnh [12-test-upload.png](../evidence/12-test-upload.png) ghi nhận thao tác upload bằng Presigned PUT URL trả về HTTP 200.

### 2.2. Endpoint `GET /result/{file_id}`

**Chức năng:** Tra cứu trạng thái chuyển đổi và cấp URL tải kết quả khi quá trình xử lý hoàn tất.

API Handler Lambda đọc object `output/{file_id}/status.json` trên S3 để xác định trạng thái hiện tại.

**Trường hợp 1 — Đang xử lý (`PROCESSING`):**

Nếu trạng thái chưa phải `COMPLETED`, API trả về nội dung status object hiện tại với HTTP 200.

Ví dụ:

```json
{
  "file_id": "<generated-uuid>",
  "status": "PROCESSING"
}
```

Client có thể tiếp tục gọi endpoint để truy vấn trạng thái xử lý.

**Trường hợp 2 — Hoàn tất (`COMPLETED`):**

Khi Worker đã chuyển đổi thành công, API tạo Presigned GET URL cho các tệp kết quả và đọc thông tin thời gian từ `timing.json` nếu object này tồn tại.

Ví dụ về cấu trúc response:

```json
{
  "file_id": "<generated-uuid>",
  "status": "COMPLETED",
  "download_url": "<presigned-s3-get-url>",
  "timing_ms": {
    "download": 152,
    "convert": 2967,
    "upload": 50
  }
}
```

Các giá trị timing trong ví dụ trên tương ứng với số liệu ghi nhận trong một lần kiểm thử ở Week 2.

Trường `download_url` có kiểu dữ liệu phụ thuộc số lượng tệp kết quả:

- Nếu chỉ có một tệp kết quả, API trả về một URL dạng chuỗi.
- Nếu có nhiều tệp kết quả, API trả về một mảng URL.

**Trường hợp 3 — Thất bại (`FAILED`):**

Khi quá trình chuyển đổi thất bại và Worker cập nhật `output/{file_id}/status.json` với trạng thái `FAILED`, Client có thể truy vấn lại endpoint để nhận trạng thái lỗi.

Kết quả kiểm thử thực tế trong Week 2:

- File kiểm thử: `corrupt-real.docx`.
- `file_id`: `e76758e6-35b1-4669-ac22-04bc3b752c69`.
- Worker ghi nhận sự kiện `CONVERSION_FAILED` trong CloudWatch.
- API trả về trạng thái `FAILED` cùng thông tin lỗi chuyển đổi.

Response thực tế:

```json
{
  "file_id": "e76758e6-35b1-4669-ac22-04bc3b752c69",
  "status": "FAILED",
  "error": "LibreOffice finished without producing a PDF file. The input may be corrupt or unsupported.",
  "source_key": "input/pdf/e76758e6-35b1-4669-ac22-04bc3b752c69/corrupt-real.docx"
}
```

Kết quả này xác nhận API có thể phản ánh trạng thái thất bại của quá trình chuyển đổi khi xử lý tệp không hợp lệ.

Lưu ý: Đây là kiểm thử phát hiện lỗi chuyển đổi và cập nhật trạng thái `FAILED` của Worker. Không đồng nghĩa với việc đã xác nhận toàn bộ luồng xử lý Dead Letter Queue (DLQ) đầu-cuối.

**Trường hợp 4 — Không tìm thấy yêu cầu:**

Nếu S3 không tìm thấy object `output/{file_id}/status.json` và trả về lỗi `NoSuchKey`, API xử lý trường hợp này bằng cách trả về HTTP 404.

Ví dụ:

```json
{
  "error": "file_id not found"
}
```

## 3. API Gateway và Lambda Integration

API được triển khai bằng Amazon API Gateway HTTP API, kết nối đến Lambda `doc-api-handler`.

| Thành phần | Giá trị |
|---|---|
| API Gateway | `doc-conversion-api` |
| API Type | HTTP API |
| API ID | `0b07pk26wc` |
| Region | `us-east-1` |
| Stage | `$default` |
| Deployment | Auto-deploy |
| Integration | Lambda `doc-api-handler` |
| Payload Format Version | `2.0` |

**Các route được cấu hình:**

| HTTP Method | Route | Chức năng |
|---|---|---|
| `POST` | `/upload` | Tạo yêu cầu chuyển đổi và cấp Presigned PUT URL |
| `GET` | `/result/{file_id}` | Tra cứu trạng thái và lấy Presigned GET URL |

**API Invoke URL:**

```text
https://0b07pk26wc.execute-api.us-east-1.amazonaws.com
```

Các ảnh [10a-api-gateway-routes.png](../evidence/10a-api-gateway-routes.png), [10b-api-gateway-routes.png](../evidence/10b-api-gateway-routes.png) và [10c-api-gateway-routes.png](../evidence/10c-api-gateway-routes.png) ghi nhận cấu hình API Gateway và các route.

Ảnh [10c-api-gateway-routes.png](../evidence/10c-api-gateway-routes.png) cho thấy route `POST /upload` chưa gắn authorizer tại thời điểm chụp.

**API Handler Lambda:**

- Tên function: `doc-api-handler`.
- Runtime: Python 3.12.
- Memory: 256 MB.
- Mã nguồn: `week_2/api/handler.py`.
- Bucket mặc định: `doc-conversion-24110056`, hoặc giá trị được cung cấp qua biến môi trường `BUCKET_NAME`.

Ảnh [07-lambda-functions.png](../evidence/07-lambda-functions.png) ghi nhận function trong danh sách Lambda. Ảnh [11-api-lambda-runtime.png](../evidence/11-api-lambda-runtime.png) ghi nhận runtime và cấu hình memory.

## 4. Kết quả kiểm thử tích hợp

Week 2 đã ghi nhận kiểm thử luồng upload, chuyển đổi, truy vấn kết quả và xử lý trường hợp chuyển đổi thất bại thông qua API.

**4.1. Kiểm thử chuyển đổi thành công**

Quy trình kiểm thử:

1. Gửi yêu cầu `POST /upload` với metadata của tệp và định dạng đầu ra mong muốn.
2. Nhận `file_id` và Presigned PUT URL.
3. Sử dụng URL được cấp để tải tệp lên S3.
4. S3 phát sinh sự kiện ObjectCreated và gửi message đến SQS Main Queue.
5. Worker Lambda nhận message và thực hiện chuyển đổi tài liệu.
6. Gửi yêu cầu `GET /result/{file_id}` để kiểm tra trạng thái và nhận URL tải kết quả.

**Kết quả ghi nhận trong evidence:**

| Tiêu chí | Kết quả |
|---|---|
| HTTP PUT | `200 OK` |
| Trạng thái xử lý | `COMPLETED` |
| Download time | `152 ms` |
| Convert time | `2967 ms` |
| Upload time | `50 ms` |
| Tổng thời gian ba công đoạn | `3169 ms` |

Tổng thời gian ba công đoạn được tính:

`152 + 2967 + 50 = 3169 ms`.

Các ảnh evidence:

- [12-test-upload.png](../evidence/12-test-upload.png): Ghi nhận thao tác upload bằng Presigned PUT URL trả HTTP 200.
- [13-test-result.png](../evidence/13-test-result.png): Ghi nhận API trả trạng thái `COMPLETED` và timing của lần chạy.
- [14-test-converted-pdf.png](../evidence/14-test-converted-pdf.png): Ghi nhận tệp PDF đầu ra.
- [15-test-original-vs-converted.png](../evidence/15-test-original-vs-converted.png): Đối chiếu tài liệu nguồn và tài liệu sau chuyển đổi.

**4.2. Kiểm thử xử lý tệp đầu vào bị hỏng**

Thực hiện upload một tệp DOCX không hợp lệ có tên `corrupt-real.docx` thông qua Presigned PUT URL.

Quy trình ghi nhận:

1. Client gửi yêu cầu `POST /upload` và nhận `file_id`.
2. Client upload tệp DOCX lên S3 thành công.
3. S3 phát sinh sự kiện ObjectCreated và kích hoạt luồng xử lý thông qua SQS.
4. Worker Lambda nhận tệp và thử thực hiện chuyển đổi.
5. Quá trình chuyển đổi thất bại do LibreOffice không tạo được tệp PDF đầu ra.
6. CloudWatch ghi nhận sự kiện `CONVERSION_FAILED`.
7. Client gọi `GET /result/{file_id}` và nhận trạng thái `FAILED` cùng thông tin lỗi.

**Kết quả kiểm thử:**

| Tiêu chí | Kết quả |
|---|---|
| File ID | `e76758e6-35b1-4669-ac22-04bc3b752c69` |
| Tên tệp | `corrupt-real.docx` |
| Upload lên S3 | Thành công |
| Worker xử lý | Phát hiện lỗi chuyển đổi |
| CloudWatch | Ghi nhận `CONVERSION_FAILED` |
| API result | `FAILED` |

Các ảnh evidence:

- [24-test-corrupt-file-cloudwatch.png](../evidence/24-test-corrupt-file-cloudwatch.png): Ghi nhận log `CONVERSION_STARTED` và `CONVERSION_FAILED` trong CloudWatch.
- [25-test-corrupt-file-api-failed.png](../evidence/25-test-corrupt-file-api-failed.png): Ghi nhận API trả trạng thái `FAILED` và thông tin lỗi của tệp đầu vào.

Kết quả xác nhận hệ thống có khả năng phát hiện lỗi chuyển đổi và phản ánh trạng thái thất bại thông qua API.

**Giới hạn kiểm thử:** Chức năng Dead Letter Queue (DLQ) chưa có evidence xác nhận đầy đủ luồng message lỗi được chuyển sang DLQ và xử lý thành công bởi DLQ Handler trong Week 2. Vì vậy, không kết luận DLQ end-to-end đã được kiểm thử thành công.

## 5. Bảo mật và giới hạn hiện tại

- S3 Block Public Access được ghi nhận trong ảnh [16-s3-block-public-access.png](../evidence/16-s3-block-public-access.png).
- S3 Default Encryption được ghi nhận trong ảnh [17-s3-default-encryption.png](../evidence/17-s3-default-encryption.png).
- Presigned PUT URL có thời hạn 300 giây.
- Không đưa Presigned URL còn hiệu lực vào repository hoặc tài liệu công khai.
- Route `POST /upload` chưa gắn authorizer theo evidence hiện có.
- API chỉ kiểm tra phần mở rộng tệp, chưa xác minh file signature.
- API chưa enforce giới hạn dung lượng 20 MB trong source code.
- Chưa có evidence kiểm thử đầy đủ các trường hợp lỗi đầu vào.
- Đã kiểm thử trường hợp tệp đầu vào bị hỏng và xác nhận API trả trạng thái `FAILED`.
- Chức năng DLQ chưa có evidence kiểm thử đầu-cuối thành công bằng message lỗi thực tế.