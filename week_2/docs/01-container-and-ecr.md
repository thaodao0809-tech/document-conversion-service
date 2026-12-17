# 01 — Đóng gói Container Image và triển khai Amazon ECR

## 1. Mục tiêu

Xây dựng môi trường thực thi cho Converter Worker bằng AWS Lambda Container Image. Container tích hợp LibreOffice để chuyển đổi tài liệu DOCX/XLSX sang PDF và Poppler để kết xuất PDF thành hình ảnh.

## 2. Cấu hình Dockerfile

Dockerfile tại `week_2/worker/Dockerfile` sử dụng base image:

```dockerfile
FROM public.ecr.aws/lambda/python:3.12-x86_64
```

Đây là Lambda base image sử dụng Python 3.12 và kiến trúc x86_64.

### 2.1. Thư mục tạm

Dockerfile thiết lập:

```dockerfile
ENV HOME=/tmp
ENV TMPDIR=/tmp
```

Hai biến môi trường này hướng các tiến trình sử dụng thư mục `/tmp`, phù hợp với môi trường thực thi Lambda. Worker tạo thư mục làm việc riêng theo `file_id` để lưu file đầu vào, file trung gian và LibreOffice profile.

### 2.2. Thư viện hệ thống và font

Dockerfile cài đặt các gói hệ thống thông qua `dnf`, bao gồm:

- `poppler-utils`: cung cấp công cụ `pdftoppm` để chuyển PDF thành hình ảnh.
- `fontconfig`: quản lý và cập nhật font.
- `dejavu-sans-fonts`, `dejavu-serif-fonts`.
- `google-noto-sans-fonts`, `google-noto-serif-fonts`.
- Các thư viện phục vụ LibreOffice như `cairo`, `cups-libs`, `dbus-libs`, `libSM`, `libICE`, `libX11`, `libXext`, `libXrender`, `libXinerama`, `mesa-libGL` và `libxslt`.

Sau khi cài đặt font, Dockerfile chạy `fc-cache -f -v` để cập nhật font cache.

### 2.3. Cài đặt LibreOffice

Container tải gói LibreOffice phiên bản `24.8.4.2` dành cho Linux x86-64 từ kho lưu trữ của The Document Foundation.

Các bước chính:

1. Tải gói RPM dạng nén.
2. Giải nén gói cài đặt.
3. Tìm thư mục `RPMS`.
4. Cài đặt các gói RPM.
5. Tạo symbolic link `/usr/local/bin/libreoffice` trỏ đến chương trình `soffice`.
6. Chạy `libreoffice --version`.
7. Xóa các tệp cài đặt tạm.

LibreOffice được gọi ở chế độ headless trong Worker nên không cần giao diện đồ họa.

### 2.4. Python dependency và Lambda handler

File `requirements.txt` hiện khai báo:

```text
boto3>=1.34.0
```

Dockerfile cài đặt dependency và sao chép `app.py` vào thư mục Lambda task root.

Entrypoint:

```dockerfile
CMD ["app.handler"]
```

Lambda sử dụng hàm `handler` trong `app.py` làm điểm tiếp nhận sự kiện SQS.

## 3. Thông tin Amazon ECR

| Thuộc tính      | Giá trị                                                             |
| ----------------- | --------------------------------------------------------------------- |
| AWS Region        | `us-east-1`                                                         |
| AWS Account ID    | `151055672046`                                                      |
| ECR Repository    | `doc-converter-lambda`                                              |
| Repository URI    | `151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda` |
| Kiến trúc image | `linux/amd64` (`x86_64`)                                          |

Ảnh [06-ecr-container-image.png](../evidence/06-ecr-container-image.png) ghi nhận repository `doc-converter-lambda` và Container Image được lưu trữ trên Amazon ECR.

## 4. Quy trình Build và Push Image

Các lệnh dưới đây mô tả quy trình build và push image tương thích với AWS Lambda.

### Bước 1 — Đăng nhập ECR

```powershell
aws ecr get-login-password --region us-east-1 |
docker login --username AWS --password-stdin 151055672046.dkr.ecr.us-east-1.amazonaws.com
```

### Bước 2 — Build image

```powershell
docker buildx build --platform linux/amd64 --provenance=false --output type=docker -t doc-converter-lambda:latest .\week_2\worker
```

Trong quá trình triển khai, tùy chọn `--provenance=false` được sử dụng để tránh định dạng manifest không tương thích với AWS Lambda.

### Bước 3 — Gắn tag và Push

```powershell
docker tag doc-converter-lambda:latest 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:week2-failed-status

docker push 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:week2-failed-status
```

Image được push thành công lên ECR với digest:

```text
sha256:b6f3003273d2ff9acf16cb71e759510a55f4e1ec9fd8cc985721e57e2ab2e77b
```

## 5. Cập nhật AWS Lambda Worker

Sau khi push image thành công, Lambda Worker được cập nhật để sử dụng image mới từ ECR.

```powershell
aws lambda update-function-code `
    --function-name doc-converter-worker `
    --image-uri 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:week2-failed-status `
    --region us-east-1
```

Kết quả cập nhật được xác nhận bằng lệnh:

```powershell
aws lambda get-function-configuration `
    --function-name doc-converter-worker `
    --region us-east-1 `
    --query "{State:State,LastUpdateStatus:LastUpdateStatus,LastUpdateStatusReason:LastUpdateStatusReason}" `
    --output json
```

Kết quả thực tế:

```json
{
    "State": "Active",
    "LastUpdateStatus": "Successful",
    "LastUpdateStatusReason": null
}
```

Như vậy, AWS Lambda đã chấp nhận và triển khai image mới thành công.

## 6. Kết quả và phạm vi xác nhận

- Dockerfile định nghĩa môi trường Lambda Python 3.12 x86_64.
- Container tích hợp LibreOffice `24.8.4.2`, Poppler và các bộ font được khai báo trong Dockerfile.
- ECR repository `doc-converter-lambda` lưu trữ image triển khai.
- Image mới có tag `week2-failed-status` và đã được cập nhật vào Lambda Worker.
- Lambda `doc-converter-worker` có trạng thái `Active`, `LastUpdateStatus: Successful`.
- Ảnh [06-ecr-container-image.png](../evidence/06-ecr-container-image.png) ghi nhận ECR repository.
- Ảnh [07-lambda-functions.png](../evidence/07-lambda-functions.png) ghi nhận Lambda Functions sử dụng Package type `Image`.

Các thông tin về cấu hình image được mô tả dựa trên Dockerfile và kết quả triển khai thực tế. Kết quả kiểm thử chức năng chuyển đổi, xử lý file lỗi và trạng thái API được tổng hợp riêng trong `04-testing-and-evidence.md`

# 01 — Đóng gói Container Image và triển khai Amazon ECR

## 1. Mục tiêu

Xây dựng môi trường thực thi cho Converter Worker bằng AWS Lambda Container Image. Container cần tích hợp LibreOffice để chuyển đổi tài liệu DOCX/XLSX sang PDF và Poppler để kết xuất PDF thành hình ảnh.

## 2. Cấu hình Dockerfile

Dockerfile tại `week_2/worker/Dockerfile` sử dụng base image:

```dockerfile
FROM public.ecr.aws/lambda/python:3.12-x86_64
```

Đây là Lambda base image sử dụng Python 3.12 và kiến trúc x86_64.

### 2.1. Thư mục tạm

Dockerfile thiết lập:

```dockerfile
ENV HOME=/tmp
ENV TMPDIR=/tmp
```

Hai biến môi trường này hướng các tiến trình sử dụng thư mục `/tmp`, phù hợp với môi trường thực thi Lambda. Worker tạo thư mục làm việc riêng theo `file_id` để lưu file đầu vào, file trung gian và LibreOffice profile.

### 2.2. Thư viện hệ thống và font

Dockerfile cài đặt các gói hệ thống thông qua `dnf`, bao gồm:

- `poppler-utils`: cung cấp công cụ `pdftoppm` để chuyển PDF thành hình ảnh.
- `fontconfig`: quản lý và cập nhật font.
- `dejavu-sans-fonts`, `dejavu-serif-fonts`.
- `google-noto-sans-fonts`, `google-noto-serif-fonts`.
- Các thư viện phục vụ LibreOffice như `cairo`, `cups-libs`, `dbus-libs`, `libSM`, `libICE`, `libX11`, `libXext`, `libXrender`, `libXinerama`, `mesa-libGL` và `libxslt`.

Sau khi cài đặt font, Dockerfile chạy `fc-cache -f -v` để cập nhật font cache.

### 2.3. Cài đặt LibreOffice

Container tải gói LibreOffice phiên bản `24.8.4.2` dành cho Linux x86-64 từ kho lưu trữ của The Document Foundation.

Các bước chính:

1. Tải gói RPM dạng nén.
2. Giải nén gói cài đặt.
3. Tìm thư mục `RPMS`.
4. Cài đặt các gói RPM.
5. Tạo symbolic link `/usr/local/bin/libreoffice` trỏ đến chương trình `soffice`.
6. Chạy `libreoffice --version`.
7. Xóa các tệp cài đặt tạm.

LibreOffice được gọi ở chế độ headless trong Worker nên không cần giao diện đồ họa.

### 2.4. Python dependency và Lambda handler

File `requirements.txt` hiện khai báo:

```text
boto3>=1.34.0
```

Dockerfile cài đặt dependency và sao chép `app.py` vào thư mục Lambda task root.

Entrypoint:

```dockerfile
CMD ["app.handler"]
```

Lambda sử dụng hàm `handler` trong `app.py` làm điểm tiếp nhận sự kiện SQS.

## 3. Thông tin Amazon ECR

| Thuộc tính      | Giá trị                                                             |
| ----------------- | --------------------------------------------------------------------- |
| AWS Region        | `us-east-1`                                                         |
| AWS Account ID    | `151055672046`                                                      |
| ECR Repository    | `doc-converter-lambda`                                              |
| Repository URI    | `151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda` |
| Kiến trúc image | `linux/amd64` (`x86_64`)                                          |

Ảnh [06-ecr-container-image.png](../evidence/06-ecr-container-image.png) ghi nhận repository `doc-converter-lambda` và Container Image được lưu trữ trên Amazon ECR.

## 4. Quy trình Build và Push Image

Các lệnh dưới đây mô tả quy trình build và push image được sử dụng trong tài liệu triển khai.

### Bước 1 — Đăng nhập ECR

```powershell
aws ecr get-login-password --region us-east-1 |
docker login --username AWS --password-stdin 151055672046.dkr.ecr.us-east-1.amazonaws.com
```

### Bước 2 — Build image

```powershell
docker buildx build --no-cache --platform linux/amd64 --provenance=false --load -t doc-converter:test -f .\week_2\worker\Dockerfile .\week_2\worker
```

### Bước 3 — Gắn tag và Push

```powershell
docker tag doc-converter:test 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:latest

docker push 151055672046.dkr.ecr.us-east-1.amazonaws.com/doc-converter-lambda:latest
```

## 5. Kết quả và phạm vi xác nhận

- Dockerfile định nghĩa môi trường Lambda Python 3.12 x86_64.
- Container tích hợp LibreOffice `24.8.4.2`, Poppler và các bộ font được khai báo trong Dockerfile.
- ECR repository `doc-converter-lambda` có ảnh minh chứng trong [06-ecr-container-image.png](../evidence/06-ecr-container-image.png).
- Danh sách Lambda Functions ghi nhận `doc-converter-worker` sử dụng Package type `Image`, theo ảnh minh chứng [07-lambda-functions.png](../evidence/07-lambda-functions.png).

Các thông tin về cấu hình image được mô tả dựa trên Dockerfile và evidence hiện có. Không sử dụng tài liệu này để khẳng định mọi định dạng chuyển đổi đã được kiểm thử thành công; kết quả kiểm thử được tổng hợp riêng trong `04-testing-and-evidence.md`.