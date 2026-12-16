
# 01 — Đóng Gói Container Image & Triển Khai Amazon ECR

## 1. Thiết kế `Dockerfile` trên Amazon Linux 2023 (`python:3.12-x86_64`)

Base image `public.ecr.aws/lambda/python:3.12-x86_64` sử dụng nền tảng **Amazon Linux 2023 (`dnf`)**, không tích hợp sẵn LibreOffice trong kho mặc định. Do đó, `worker/Dockerfile` được cấu hình theo 4 lớp kỹ thuật:

1. **Cấu hình thư mục tạm có quyền ghi (`ENV HOME=/tmp`, `ENV TMPDIR=/tmp`):** Hệ thống tệp gốc của AWS Lambda ở chế độ chỉ đọc (`Read-Only`), chỉ cho phép ghi tại `/tmp`. Kết hợp với tham số `-env:UserInstallation=file:///tmp/{file_id}/out/lo_profile` trong `worker/app.py`, LibreOffice khởi tạo profile cô lập cho từng request mà không gặp lỗi quyền ghi.
2. **Cài đặt thư viện đồ họa nền, Poppler & Font tiếng Việt (`dnf install`):**
   - **Thư viện hệ thống bắt buộc cho LibreOffice Headless:** `cairo`, `cups-libs`, `dbus-libs`, `libSM`, `libICE`, `libX11`, `libXext`, `libXrender`, `libXinerama`, `mesa-libGL`, `libxslt`.
   - **Chuyển đổi PDF sang ảnh:** `poppler-utils` cung cấp lệnh `pdftoppm` (`-png` / `-jpeg`, `-r 150`).
   - **Bộ font Unicode / Tiếng Việt:** `google-noto-sans-fonts`, `google-noto-serif-fonts`, `dejavu-sans-fonts`, `dejavu-serif-fonts` kèm `fontconfig` (`fc-cache -f -v`) giúp hiển thị chuẩn dấu tiếng Việt khi xuất PDF và ảnh.
3. **Cài đặt trực tiếp LibreOffice `24.8.4.2` (RPM):**
   - Tải gói lưu trữ chính thức `LibreOffice_24.8.4.2_Linux_x86-64_rpm.tar.gz` từ Document Foundation Archive, giải nén và cài toàn bộ gói trong `RPMS/` bằng `rpm -Uvh`.
   - Tạo liên kết mềm `/opt/libreoffice24.8/program/soffice` → `/usr/local/bin/libreoffice`, xác minh bằng `libreoffice --version` và xóa sạch tệp cài đặt tạm trong `/tmp` để giảm dung lượng image.
4. **Cài đặt Python SDK & Entrypoint:** Cài `boto3>=1.34.0` từ `requirements.txt` vào `${LAMBDA_TASK_ROOT}` và trỏ `CMD ["app.handler"]`.

## 2. Quy trình Build & Push lên Amazon ECR

- **Repository URI:** `https://amazonaws.com`
- **Kiến trúc mục tiêu:** `linux/amd64` (`x86_64`)

```bash
# 1. Đăng nhập Amazon ECR tại vùng us-east-1
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin https://amazonaws.com

# 2. Build Docker image chuẩn kiến trúc linux/amd64 cho AWS Lambda
docker build --platform linux/amd64 -t doc-converter-lambda:v1 ./worker

# 3. Gắn tag và đẩy image lên repository
docker tag doc-converter-lambda:v1 https://amazonaws.com
docker push https://amazonaws.com
```

## 3. Kiểm tra sau triển khai

- Trên AWS ECR Console: Image tag `v1` hiển thị trạng thái `Active`, kiến trúc `linux/amd64`, đầy đủ LibreOffice `24.8.4.2`, `pdftoppm` và font Unicode.
- Minh chứng lưu tại [`evidence/`](../evidence/).
