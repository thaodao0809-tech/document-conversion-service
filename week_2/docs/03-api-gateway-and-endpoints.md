# 03 — Đặc Tả API Gateway & API Handler Lambda

## 1. Kiến trúc giao tiếp qua S3 Presigned URLs

Hệ thống sử dụng mô hình **S3 Presigned URL** để Client truyền dữ liệu trực tiếp đến Amazon S3 thay vì gửi toàn bộ nội dung tệp qua API Gateway.

Cách tiếp cận này giúp giảm lượng dữ liệu đi qua API Gateway và phù hợp với kiến trúc xử lý tài liệu bất đồng bộ.

Quy trình giao tiếp gồm ba bước:

1. **Yêu cầu URL tải lên:** Client gửi metadata của tệp đến `POST /upload`. API Handler Lambda kiểm tra thông tin đầu vào, tạo `file_id`, khởi tạo trạng thái xử lý và cấp Presigned PUT URL có thời hạn 300 giây.
2. **Tải tệp lên S3:** Client sử dụng Presigned PUT URL để tải nội dung tệp trực tiếp vào S3 theo cấu trúc `input/{target_format}/{file_id}/{filename}`.
3. **Truy vấn kết quả:** Client gọi `GET /result/{file_id}` để kiểm tra trạng thái xử lý. Khi hoàn tất, API cấp Presigned GET URL để tải tệp kết quả.

Tệp kiểm thử của dự án có kích thước không vượt quá 20 MB.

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

- `filename` phải được cung cấp và có phần mở rộng thuộc danh sách hỗ trợ: `.docx`, `.xlsx`.
- `target_format` phải thuộc một trong các định dạng: `pdf`, `png`, `jpg`.
- Nếu dữ liệu không hợp lệ, API trả về lỗi `400 Bad Request`.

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

- `file_id`: Mã định danh duy nhất của yêu cầu chuyển đổi.
- `upload_url`: URL cho phép Client tải tệp trực tiếp lên S3.
- `expires_in`: Thời hạn sử dụng URL, tính bằng giây.

### 2.2. Endpoint `GET /result/{file_id}`

**Chức năng:** Tra cứu trạng thái chuyển đổi và cấp URL tải kết quả khi quá trình xử lý hoàn tất.

API Handler Lambda đọc `output/{file_id}/status.json` để xác định trạng thái hiện tại.

**Trường hợp 1 — Đang xử lý (`PROCESSING`):**

API trả về trạng thái hiện tại để Client tiếp tục truy vấn sau.

```json
{
  "file_id": "<generated-uuid>",
  "status": "PROCESSING"
}
```

**Trường hợp 2 — Hoàn tất (`COMPLETED`):**

Khi Worker đã chuyển đổi thành công, API tạo Presigned GET URL cho các tệp kết quả và đọc thông tin thời gian từ `timing.json`.

Ví dụ với một tệp PDF:

```json
{
  "file_id": "<generated-uuid>",
  "status": "COMPLETED",
  "download_url": "<presigned-s3-get-url>",
  "timing_ms": {
    "download": 110,
    "convert": 6411,
    "upload": 85
  }
}
```

Trường `download_url` có kiểu dữ liệu phụ thuộc số lượng tệp kết quả:

- Nếu chỉ có một tệp kết quả, API trả về một URL dạng chuỗi.
- Nếu có nhiều tệp kết quả, chẳng hạn các ảnh PNG/JPG tương ứng từng trang PDF, API trả về một mảng URL.

**Trường hợp 3 — Thất bại (`FAILED`):**

Khi quá trình xử lý thất bại và thông tin trạng thái đã được DLQ Handler ghi nhận, API có thể trả về trạng thái `FAILED` khi truy vấn lại.

DLQ Handler được thiết kế để cập nhật `output/{file_id}/status.json` với trạng thái thất bại và thông tin thời điểm xử lý lỗi.

Chức năng này đã được triển khai ở mức cấu hình, nhưng chưa được kiểm thử đầu-cuối bằng một message lỗi thực tế. Vì vậy, chưa xem đây là kết quả kiểm thử thành công.

**Trường hợp 4 — Không tìm thấy yêu cầu:**

Nếu không tồn tại tệp trạng thái tương ứng với `file_id`, API cần xử lý trường hợp S3 không tìm thấy object. Mã HTTP và cấu trúc phản hồi cụ thể cần đối chiếu với phần xử lý ngoại lệ trong API Handler Lambda.

## 3. API Gateway và Lambda Integration

API được triển khai bằng Amazon API Gateway HTTP API, kết nối đến Lambda `doc-api-handler`.

| Thành phần           | Giá trị                  |
| ---------------------- | -------------------------- |
| API Gateway            | `doc-conversion-api`     |
| API Type               | HTTP API                   |
| API ID                 | `0b07pk26wc`             |
| Stage                  | `$default`               |
| Deployment             | Auto-deploy                |
| Integration            | Lambda `doc-api-handler` |
| Payload Format Version | `2.0`                    |

**Các route được cấu hình:**

| HTTP Method | Route                 | Chức năng                                             |
| ----------- | --------------------- | ------------------------------------------------------- |
| `POST`    | `/upload`           | Tạo yêu cầu chuyển đổi và cấp Presigned PUT URL |
| `GET`     | `/result/{file_id}` | Tra cứu trạng thái và lấy Presigned GET URL        |

**API Invoke URL:**

```text
https://0b07pk26wc.execute-api.us-east-1.amazonaws.com
```

## 4. Kết quả kiểm thử tích hợp

Đã thực hiện kiểm thử đầu-cuối với tệp `4.docx`, định dạng đầu ra PDF.

Quy trình kiểm thử:

1. Gửi yêu cầu `POST /upload` với tên tệp `4.docx` và định dạng đích `pdf`.
2. Nhận `file_id` và Presigned PUT URL.
3. Sử dụng URL được cấp để tải tệp lên S3.
4. S3 phát sinh sự kiện ObjectCreated, đưa message vào SQS Main Queue.
5. Worker Lambda nhận message và thực hiện chuyển đổi DOCX sang PDF.
6. Gửi yêu cầu `GET /result/{file_id}` để kiểm tra kết quả.

**Kết quả ghi nhận:**

| Tiêu chí                       | Kết quả     |
| -------------------------------- | ------------- |
| Tệp đầu vào                  | `4.docx`    |
| Định dạng đầu ra            | PDF           |
| HTTP PUT                         | `200 OK`    |
| Trạng thái xử lý             | `COMPLETED` |
| Download time                    | `110 ms`    |
| Convert time                     | `6411 ms`   |
| Upload time                      | `85 ms`     |
| Tổng thời gian ba công đoạn | `6606 ms`   |

Kết quả cho thấy luồng xử lý từ API Gateway, S3, SQS đến Worker Lambda và trả kết quả qua API đã hoạt động thành công với trường hợp kiểm thử DOCX sang PDF.
