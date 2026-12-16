# 01 — Đóng Gói Container Image & Triển Khai Amazon ECR

## 1. Thiết kế Dockerfile trên Amazon Linux 2023

Base image `public.ecr.aws/lambda/python:3.12-x86_64` sử dụng nền tảng **Amazon Linux 2023**, với trình quản lý gói `dnf`. LibreOffice không được tích hợp sẵn trong base image nên cần cài đặt bổ sung các thành phần phục vụ chuyển đổi tài liệu.

Dockerfile được thiết kế theo các lớp kỹ thuật sau:

1. **Cấu hình thư mục tạm có quyền ghi**

   - Thiết lập `HOME=/tmp` và `TMPDIR=/tmp` để các tiến trình sử dụng thư mục tạm có quyền ghi trong môi trường AWS Lambda.
   - LibreOffice sử dụng profile riêng trong thư mục `/tmp/<file_id>/out/lo_profile` thông qua tham số `-env:UserInstallation`, hạn chế xung đột profile giữa các lần xử lý.
2. **Cài đặt thư viện hệ thống, Poppler và font**

   - Các thư viện hệ thống phục vụ LibreOffice Headless: `cairo`, `cups-libs`, `dbus-libs`, `libSM`, `libICE`, `libX11`, `libXext`, `libXrender`, `libXinerama`, `mesa-libGL`, `libxslt`.
   - Cài đặt `poppler-utils` để sử dụng công cụ `pdftoppm`, hỗ trợ chuyển đổi PDF sang ảnh PNG/JPEG.
   - Cài đặt các bộ font Unicode như Google Noto Sans, Google Noto Serif, DejaVu Sans và DejaVu Serif, kết hợp `fontconfig` để hỗ trợ hiển thị nội dung tiếng Việt.
3. **Cài đặt LibreOffice 24.8.4.2**

   - Sử dụng gói RPM LibreOffice phiên bản `24.8.4.2` dành cho Linux x86-64.
   - Giải nén gói cài đặt và cài đặt các RPM cần thiết vào container.
   - Tạo đường dẫn thực thi LibreOffice tại `/usr/local/bin/libreoffice`.
   - Kiểm tra phiên bản bằng lệnh `libreoffice --version` và loại bỏ các tệp cài đặt tạm sau khi hoàn tất.
4. **Cài đặt Python SDK và cấu hình Entrypoint**

   - Cài đặt các thư viện Python được khai báo trong `requirements.txt`, bao gồm `boto3`.
   - Cấu hình Lambda Entrypoint bằng `CMD ["app.handler"]` để AWS Lambda gọi hàm xử lý chính trong `app.py`.

## 2. Quy trình Build và Push lên Amazon ECR

**Thông tin Repository**

| Thuộc tính           | Giá trị                                                             |
| ---------------------- | --------------------------------------------------------------------- |
| AWS Region             | `us-east-1`                                                         |
| AWS Account ID         | `151055672046`                                                      |
| ECR Repository         | `doc-converter-lambda`                                              |
| Repository URI         | `151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda` |
| Kiến trúc mục tiêu | `linux/amd64` (`x86_64`)                                          |

Quy trình triển khai container image gồm các bước:

**Bước 1 — Đăng nhập Amazon ECR**

```powershell
aws ecr get-login-password --region us-east-1 |
docker login --username AWS --password-stdin 151055672046.dkr.ecr.us-east-1.amazonaws.com
```

**Bước 2 — Build image cho kiến trúc AWS Lambda**

```powershell
docker buildx build --no-cache --platform linux/amd64 --provenance=false --load -t doc-converter:test -f .\week_2\worker\Dockerfile .\week_2\worker
```

**Bước 3 — Gắn tag và Push image lên ECR**

```powershell
docker tag doc-converter:test 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:latest

docker push 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:latest
```

## 3. Kiểm tra sau triển khai

Sau khi push, kiểm tra repository `doc-converter-lambda` trên Amazon ECR Console để xác nhận:

- Container image đã xuất hiện trong repository.
- Image sử dụng kiến trúc `linux/amd64`, tương thích với cấu hình Lambda `x86_64`.
- Image được build từ Dockerfile có tích hợp LibreOffice `24.8.4.2`, Poppler và các bộ font Unicode.
- Image có thể được sử dụng làm container image cho Lambda Worker.

Minh chứng triển khai được lưu trong thư mục `evidence/` của repository.
