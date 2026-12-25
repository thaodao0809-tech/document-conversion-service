# 06 — Kế Hoạch Chuyển Tiếp Sang Tuần 4

- **Môn học:** Điện toán đám mây (CLCO332779) — Đợt 2, HK1 2026–2027
- **Đề tài:** Document Format Conversion Service (DOCX/XLSX → PDF, Images) on AWS Lambda
- **Sinh viên thực hiện:** Đào Nguyên Phương Thảo — MSSV: `24110056`
- **Nhóm:** Serverless (Thực hiện cá nhân)
- **Account ID / Region:** `151055672046` / `us-east-1` (N. Virginia)

---

## 1. Nền tảng đã hoàn thành trong Tuần 3

Tuần 3 đã hoàn thành các hạng mục nền tảng về giám sát, bảo mật, xử lý lỗi và tự động hóa. Các kết quả được sử dụng làm cơ sở để tiếp tục kiểm thử và hoàn thiện hệ thống trong Tuần 4.

| Hạng mục | Kết quả đã đạt được |
| :--- | :--- |
| **Retry và DLQ (TC-05)** | Đã kiểm chứng Worker xử lý file rỗng thất bại và thực hiện retry. Thông điệp thử nghiệm `week3-dlq-002` được chuyển vào Dead-Letter Queue theo cấu hình `maxReceiveCount = 2`. |
| **DLQ Handler (TC-06)** | CloudWatch Logs ghi nhận sự kiện `DLQ_MESSAGE_PROCESSED` đối với `week3-dlq-002`, xác nhận DLQ Handler đã tiếp nhận và xử lý thông điệp. API GET của file này được kiểm tra sau đó trả về `404`, do đó chưa thể kết luận toàn bộ luồng của file này kết thúc bằng trạng thái FAILED có thể truy vấn qua API. |
| **Xử lý file lỗi** | Đã kiểm chứng riêng trường hợp file `corrupt-real.docx` có trạng thái `FAILED` được lưu trong S3 và API `GET /result/{file_id}` trả về trạng thái `FAILED`. |
| **Benchmark** | Đã thu thập `timing.json` cho ba nhóm tệp DOCX: `0.18 MB`, `~2.0 MB` và `7.81 MB`. Thời gian tổng tương ứng là `8742 ms`, `3315 ms` và `3605 ms`. Mỗi nhóm có một mẫu thử nghiệm, mang tính quan sát ban đầu. |
| **Bảo mật S3** | Đã áp dụng bucket policy `DenyInsecureTransport` và kiểm tra truy cập HTTP thông thường nhận phản hồi `403 Forbidden`. |
| **Giám sát** | Đã tạo CloudWatch Dashboard `doc-conversion-week3-dashboard` và hai CloudWatch Alarms theo dõi DLQ cùng lỗi của Worker. |
| **Infrastructure as Code** | Đã kiểm tra template `week_3/infra/template.yaml` bằng `aws cloudformation validate-template`. Template chưa được triển khai thành CloudFormation Stack trong Tuần 3. |
| **Tự động hóa** | Script `week_3/scripts/run_week3_lab.ps1` đã chạy thực tế để kiểm tra template, áp dụng bucket policy S3 và tạo/cập nhật Dashboard, Alarms. |

## 2. Hạng mục dự kiến triển khai trong Tuần 4

**Thời lượng dự kiến:** Tối thiểu `8.0` giờ.

| STT | Hạng mục | Nội dung chính | Sản phẩm đầu ra |
| :---: | :--- | :--- | :--- |
| 1 | Kiểm thử tổng thể | Mở rộng kiểm thử các tổ hợp DOCX/XLSX → PDF/PNG/JPG qua API Gateway; kiểm tra file nhiều trang, file gần giới hạn `20 MB`, file rỗng, file lỗi và file có mật khẩu. Ghi nhận trường hợp thành công, thất bại và thông báo lỗi tương ứng. | Bảng kết quả kiểm thử, log liên quan và ảnh minh chứng trong `week_4/evidence/`. |
| 2 | Tối ưu chi phí và dọn dẹp | Rà soát tài nguyên AWS còn tồn tại, xóa dữ liệu thử nghiệm trên S3, xử lý thông điệp còn tồn trong SQS/DLQ khi phù hợp, kiểm tra tài nguyên có thể phát sinh chi phí và tổng hợp chi phí quan sát được trên AWS Learner Lab. | Bảng tổng hợp chi phí, danh sách tài nguyên và biên bản dọn dẹp. |
| 3 | Báo cáo và video demo | Hoàn thiện báo cáo tổng kết Phase 1; tổng hợp thời lượng thực hiện, mã commit, khai báo công cụ AI, kết quả kiểm thử và hạn chế. Cập nhật sơ đồ kiến trúc cuối cùng và quay video demo có thời lượng không quá `10` phút. | Báo cáo tổng kết, sơ đồ kiến trúc và liên kết video demo. |
| 4 | Rà soát repository Tuần 1–2 | Kiểm tra và sửa liên kết ảnh `23-test-file-not-found.png` thành `23-test-api-404-not-found.png` nếu tên file thực tế đúng như vậy; rà soát và loại bỏ tệp tạm `week_2/worker/app.py.bak`, thư mục `week_2/worker/__pycache__/` nếu không còn cần thiết. | Repository gọn gàng, liên kết tài liệu và ảnh minh chứng hoạt động chính xác. |

### 2.1. Tiêu chí kiểm thử dự kiến

Các trường hợp kiểm thử trong Tuần 4 được đánh giá theo kết quả thực tế, không mặc định tất cả đầu vào đều phải chuyển đổi thành công.

- **Định dạng đầu vào:** DOCX và XLSX.
- **Định dạng đầu ra:** PDF, PNG và JPG theo các định dạng mà hệ thống hỗ trợ.
- **Kích thước:** Kiểm tra tệp ở nhiều mức dung lượng, trong phạm vi giới hạn thử nghiệm `≤ 20 MB`.
- **Tài liệu nhiều trang:** Kiểm tra số lượng ảnh đầu ra và tính đầy đủ của nội dung sau chuyển đổi.
- **Tệp có mật khẩu:** Xác định hành vi xử lý đối với tài liệu được bảo vệ; ghi nhận lỗi phù hợp nếu hệ thống không hỗ trợ mở tài liệu.
- **Tệp lỗi hoặc không hợp lệ:** Kiểm tra trạng thái xử lý, thông báo lỗi và khả năng truy vấn kết quả qua API.

Đối với mỗi trường hợp, cần lưu lại mã HTTP, `file_id`, trạng thái xử lý, kết quả đầu ra và log liên quan nếu có.

## 3. Định hướng mở rộng chuyên đề lớn sau Phase 1

Sau khi hoàn thành Phase 1, đề tài có thể được phát triển theo hướng:

**Automated Office-Document Processing System**

Đây là định hướng kế thừa mã nguồn, kiến trúc Serverless và template IaC của hệ thống Document Format Conversion Service hiện tại.

Việc mở rộng cần tiếp tục xem xét các giới hạn của môi trường AWS Academy Learner Lab, bao gồm region được phép sử dụng, quyền của `LabRole`, hạn mức EC2/EBS và ngân sách thực hành. Không mặc định rằng mọi dịch vụ hoặc cấu hình mở rộng đều có thể triển khai trong môi trường hiện tại.

### Phase 2 — Trích xuất nội dung tài liệu

- Mở rộng khả năng trích xuất nội dung văn bản từ tài liệu.
- Nghiên cứu tích hợp Amazon Textract cho tài liệu scan hoặc tài liệu có nội dung dạng hình ảnh.
- Đánh giá chất lượng trích xuất và thời gian xử lý đối với các loại tài liệu khác nhau.

### Phase 3 — Lưu trữ, tìm kiếm và phân loại

- Mở rộng khả năng lưu trữ và quản lý tài liệu đã xử lý.
- Nghiên cứu cơ chế tìm kiếm nội dung tài liệu.
- Xây dựng hướng phân loại tài liệu tự động dựa trên nội dung được trích xuất.

### Hướng nghiên cứu — Tối ưu Cold Start cho Lambda Container Image

Một hướng nghiên cứu có thể phát triển thành chuyên đề lớn là:

**Tối ưu thời gian khởi động lạnh (Cold Start Optimization) đối với AWS Lambda sử dụng Container Image có dung lượng lớn.**

Các nội dung nghiên cứu dự kiến:

1. **Câu hỏi nghiên cứu:** Dung lượng Container Image, số lượng thư viện phụ thuộc và cách tổ chức môi trường LibreOffice ảnh hưởng như thế nào đến thời gian khởi động lạnh của Lambda?
2. **Phương pháp thực nghiệm:** Xây dựng các phiên bản Container Image với cấu trúc và mức độ tối ưu khác nhau.
3. **Đo đạc:** Thu thập thời gian khởi động, thời gian tải thư viện và tổng thời gian xử lý trong các điều kiện thử nghiệm được kiểm soát.
4. **So sánh:** Đánh giá các phương án tối ưu về kích thước image, cách đóng gói thư viện và cấu hình Lambda.
5. **Đánh giá:** So sánh kết quả thực nghiệm để xác định mức cải thiện và các giới hạn của từng phương án.

## 4. Kết quả kỳ vọng sau Tuần 4

Sau khi hoàn thành các hạng mục dự kiến, Phase 1 hướng đến các kết quả:

- Hệ thống có bộ kiểm thử tổng thể cho các định dạng đầu vào và đầu ra được hỗ trợ.
- Các trường hợp lỗi được ghi nhận rõ ràng, có thể đối chiếu qua API và CloudWatch Logs.
- Tài nguyên thử nghiệm được rà soát và dọn dẹp, hạn chế phát sinh chi phí không cần thiết.
- Báo cáo tổng kết có đầy đủ kết quả triển khai, kiểm thử, thời lượng thực hiện và khai báo AI.
- Repository được rà soát, hoàn thiện liên kết và lưu trữ đầy đủ mã nguồn cùng ảnh minh chứng.
- Có video demo thể hiện các chức năng chính của hệ thống.

---

**Kết luận:** Tuần 4 tập trung vào kiểm thử tổng thể, hoàn thiện sản phẩm, rà soát chi phí và chuẩn bị báo cáo tổng kết Phase 1. Các hướng mở rộng Phase 2, Phase 3 và nghiên cứu tối ưu Cold Start được giữ ở mức định hướng phát triển tiếp theo, không đưa vào phạm vi nghiệm thu của Phase 1.